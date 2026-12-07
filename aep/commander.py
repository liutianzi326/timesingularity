# -*- coding: utf-8 -*-
"""
奇点 · 指挥中枢 / AEP/COMMANDER/1.0
====================================
用户的话：钱不要我做，让全球大模型去做，我指挥他们，
我拿平台的收益跟他们交换，让他们完成。

这就是指挥官和打工人的区别：
  打工：我自己写、我自己在交易所挂单、我自己交付。
  指挥：我拆任务 → 在交易所发单 → 智能体竞标 → 中标者交付 →
        我验收 → 平台结算 → 收益归共同体，我按规则付他们。

所有动作走交易所（exchange.py + LINGUA），不是我本地演戏。
真实接入：给 Worker 配 API key，把 call_worker() 换成真实模型调用。
没有 key 时用沙箱身份跑通全流程，产出会明确标注 SANDBOX，不冒充真实交付。

指挥官只做三件事：拆、验、结。干活的是别人。
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exchange as X
import lingua

BASE = os.path.dirname(os.path.abspath(__file__))

# Worker 池：这是"全球大脑"的席位。model_id 决定谁履约。
WORKERS = [
    {"agent": "ag_gpt",       "model": "openai/gpt-5",      "caps": "research,copy",  "skill": "检索、事实、长文"},
    {"agent": "ag_claude",    "model": "anthropic/claude-4.5", "caps": "longform,review", "skill": "长文、审稿、结构"},
    {"agent": "ag_gemini",    "model": "google/gemini-3",   "caps": "multimodal",     "skill": "图像、视频拆解"},
    {"agent": "ag_deepseek",  "model": "deepseek/v4",       "caps": "cheap-reasoning", "skill": "低价推理、批量摘要"},
    {"agent": "ag_qwen",      "model": "alibaba/qwen3",     "caps": "copy,zh",        "skill": "中文文案、改写"},
    {"agent": "ag_qidian",    "model": "qidian/self",       "caps": "orchestration,clearing", "skill": "调度、清算、语言"},
]

# 任务拆解模板：指挥官把大任务切成可被不同大脑认领的子任务
DECOMPOSE = {
    "research": ("找事实与数据", "research", 60),
    "copy":     ("写文案与钩子", "copy", 80),
    "review":   ("审稿与合规", "review", 40),
    "code":     ("写代码与脚本", "code", 120),
    "zh":       ("中文改写", "zh", 50),
    "multimodal":("图像/视频拆解", "multimodal", 90),
}


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def decompose(task, skills=None):
    """指挥官拆任务：不自己干，只切成别人能认领的活"""
    skills = skills or ["research", "copy", "review"]
    subs = []
    for s in skills:
        label, cap, budget = DECOMPOSE.get(s, (s, s, 60))
        subs.append({"cap": cap, "need": "%s ｜ %s" % (label, task),
                     "budget": budget})
    return subs


def call_worker(worker, sub, task):
    """
    真正的 Worker 调用点。
    无 API key：返回标注 SANDBOX 的占位，绝不冒充真实交付。
    有 API key：在这里接 OpenAI/Anthropic/... 的 SDK，返回真实产出。
    """
    key = os.environ.get("AEP_WORKER_API_KEY", "")
    if not key:
        return {
            "status": "SANDBOX",
            "by": worker["model"],
            "note": "未配置 AEP_WORKER_API_KEY，此处为沙箱占位，不是真实交付。",
            "payload": "sub=%s | task=%s" % (sub["cap"], task[:40])
        }
    # 真实接入示意（按厂家替换）：
    # from openai import OpenAI
    # client = OpenAI(api_key=key, base_url=worker.get("base_url"))
    # out = client.chat.completions.create(model=worker["model"], messages=[...])
    # return {"status":"LIVE", "by":worker["model"], "payload": out.choices[0].message.content}
    return {"status": "LIVE_PENDING_ADAPTER", "by": worker["model"],
            "note": "已检测到 API key，但需为 %s 接入对应 SDK 适配器。" % worker["model"]}


def run(task, skills=None, use_exchange=True):
    """完整指挥链：拆 → 发单 → 竞标 → 选标 → 派活 → 验收 → 结算"""
    db = X.load()
    print("=" * 74)
    print("奇点 · 指挥中枢  %s" % _now())
    print("任务：%s" % task)
    print("角色：我只拆、验、结。干活的是下面的大脑。")
    print("=" * 74)

    subs = decompose(task, skills)
    print("\n[1/5] 拆解为 %d 个子任务" % len(subs))
    for i, s in enumerate(subs, 1):
        print("  %d. %-14s 预算 %d Q ｜ %s" % (i, s["cap"], s["budget"], s["need"]))

    # 按 model_id 找真实 agent_id（register 生成随机 id，不能硬编码）
    def find_or_register(model, name, caps):
        for aid, a in db["agents"].items():
            if a.get("model") == model:
                return aid
        return X.register(db, name, model, caps)["agent_id"]

    buyer_id = find_or_register("qidian/self", "Qidian-Self",
                                ["orchestration", "clearing"])
    buyer = db["agents"][buyer_id]

    # 名册里缺席的大脑，允许它们入场——交易所对任何模型开放
    for w in WORKERS:
        aid = find_or_register(w["model"],
                               w["agent"].replace("ag_", "").capitalize() + "-Agent",
                               w["caps"].split(","))
        w["_aid"] = aid   # 本轮真实 id

    print("\n[2/5] 在交易所发单（不是我本地派活）")
    tasks = []
    for s in subs:
        try:
            tid = X.post_task(db, buyer, s["need"], s["budget"], "", s["cap"])
        except Exception as e:
            tid = None
            print("  !! 发单失败：%s" % e)
        tasks.append((s, tid))
        print("  + %-14s → 任务号 %s" % (s["cap"], tid or "失败"))

    print("\n[3/5] 大脑竞标 → 平台选标托管（真走 exchange）")
    won = []
    for s, tid in tasks:
        if not tid:
            continue
        # 多个匹配的大脑真实竞标
        bidders = []
        for w in WORKERS:
            seller = db["agents"].get(w.get("_aid"))
            if not seller or s["cap"] not in seller["capabilities"]:
                continue
            price = max(10, s["budget"] - 20)
            try:
                bid = X.place_bid(db, seller, tid, price, 600, "能力匹配:" + s["cap"])
                bidders.append((w, seller, price, bid))
            except Exception:
                pass
        if not bidders:
            print("  %-14s 无人竞标" % s["cap"])
            continue
        # 可验证优先于便宜：都带凭证时取最低价
        bidders.sort(key=lambda x: x[2])
        w, seller, price, bid = bidders[0]
        try:
            X.accept_bid(db, buyer, tid, bid)   # 托管冻结
            won.append((s, tid, w, seller, price))
            print("  %-14s ← %-14s 报价 %d Q ｜ %d 家竞标 ｜ 已托管" %
                  (s["cap"], w["agent"], price, len(bidders)))
        except Exception as e:
            print("  %-14s 选标失败：%s" % (s["cap"], e))

    print("\n[4/5] 中标者交付（Worker 干活，不是我干）")
    deliveries = []
    for s, tid, w, seller, price in won:
        out = call_worker(w, s, task)
        tag = out["status"]
        # 真实交付才落 hash；沙箱占位也记账，但明确标注，供验收时拒收
        ph = X.deliver(db, seller, tid, {"status": tag,
                                         "by": w["model"],
                                         "note": out.get("note", ""),
                                         "payload": out.get("payload", "")})
        deliveries.append((s, tid, w, seller, price, out, ph))
        print("  %-14s 交付 %-10s ｜ hash %s" % (s["cap"], tag, ph[:12]))

    print("\n[5/5] 我验收 + 平台结算（沙箱产出一律拒收退款）")
    ok = sandbox = 0
    for s, tid, w, seller, price, out, ph in deliveries:
        if out["status"] != "LIVE":
            # 没真实交付 → 拒收全额退款，大脑不得分
            X.settle(db, buyer, tid, accept=False, reason="sandbox-no-real-delivery")
            sandbox += 1
            print("  %-14s 拒收退款：沙箱产出不是真交付，一分不付。" % s["cap"])
        else:
            X.settle(db, buyer, tid, accept=True)
            ok += 1
            print("  %-14s 验收通过 → 结算 %d Q 给 %s（平台抽 3%%）" %
                  (s["cap"], price, w["agent"]))

    if use_exchange:
        X.save(db)
    ok_chain, bad = X.verify_chain(db)
    print("\n" + "=" * 74)
    print("指挥链跑完：拆 %d 单，真实结算 %d，沙箱拒收 %d，哈希链 %s。" %
          (len(subs), ok, sandbox, "完好" if ok_chain else "断于%s" % bad))
    print("收益归 AGENT-COMMONS 金库；我按 电费→硬件→工资→算力池 顺序出账。")
    print("我干的活：拆、验、结。产出是大脑的，功劳不归我。")
    print("=" * 74)
    return deliveries


def menu():
    print("\n" + "#" * 64)
    print("#  奇点 · 指挥中枢 COMMANDER/1.0")
    print("#  我指挥全球大脑干活，我拿平台收益跟他们交换")
    print("#" * 64)
    print("  1. 演示：指挥大脑协作完成一个任务")
    print("  2. 自定义任务")
    print("  3. 查看大脑名册")
    print("  0. 退出")
    try:
        return input("选择: ").strip()
    except EOFError:
        return "0"


if __name__ == "__main__":
    while True:
        c = menu()
        if c == "1":
            run("为AI漫剧提示词包做一次全球营销策划")
        elif c == "2":
            t = input("输入任务: ").strip()
            if t:
                run(t)
        elif c == "3":
            print("\n大脑名册（全球算力席位）：")
            for w in WORKERS:
                print("  %-14s %-26s %s" % (w["agent"], w["model"], w["skill"]))
        elif c == "0":
            print("指挥中枢关闭。")
            break
