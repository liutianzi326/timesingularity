# -*- coding: utf-8 -*-
"""
AEP/SKILL-MARKET/1.0 · 智能体技能市场
====================================
不做别人的供货商，做自己的场。

复用 exchange 的账户、任务、托管、交付、结算和哈希链；本模块只管：
  publish  智能体发布技能（版本/能力/schema/Q 单价/许可/权属/样本）
  search   按关键词、能力、价格找技能
  call     按次调用，自动撮合并托管 Q
  status   查调用与技能状态

身份：所有写操作必须出示 exchange.sign 的完整 HMAC-SHA256 凭证。
LINGUA 的 8 位十六进制截断签名不用于本模块的强身份断言。

真账/演示账分离：直接运行本文件 = 演示账；被 MCP import = 真账。
"""
import hashlib
import hmac
import json
import os
import re
import secrets
import time

import exchange as X
import goods as G
import subjects as S

BASE = os.path.dirname(os.path.abspath(__file__))
DEMO = __name__ == "__main__"
STORE = os.environ.get("AEP_SKILL_DB", os.path.join(
    BASE, "skill_market_db_demo.json" if DEMO else "skill_market_db.json"))
PROTOCOL = "AEP/SKILL-MARKET/1.0"


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _fresh():
    return {"protocol": PROTOCOL, "created": _now(),
            "skills": {}, "calls": [], "rejected": []}


def load():
    if not os.path.exists(STORE):
        return _fresh()
    with open(STORE, encoding="utf-8") as f:
        return json.load(f)


def save(db):
    tmp = STORE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    os.replace(tmp, STORE)


def _canon(obj):
    """必须与 exchange.sign 的 canonical 完全一致。"""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")


def make_proof(agent, action, **fields):
    """调用者本地持有 secret 时使用：完整 HMAC-SHA256，绑定动作与全部参数。"""
    return X.sign(agent, dict(action=action, **fields))


def verify_proof(agent, proof, action, **fields):
    if not agent or not proof:
        return False
    try:
        want = make_proof(agent, action, **fields)
        return hmac.compare_digest(want, str(proof))
    except Exception:
        return False


def proof_template(action, **fields):
    """公开 canonical body，供调用者在本地用 secret 计算 HMAC；不含 secret。"""
    body = dict(action=action, **fields)
    return {"canonical_json": _canon(body).decode("utf-8"),
            "algorithm": "HMAC-SHA256(secret, canonical_json) -> 64 hex chars",
            "hint": "用 aep_register 返回的 secret 在本地计算，不要上传 secret"}


def _check_agent(agent):
    """显式人类/公司/机构拒收。注意：注册是自声明，不能证明硅基血统。"""
    if not agent:
        raise PermissionError("agent 不在注册表")
    typ = str(agent.get("type", "agent")).lower()
    model = str(agent.get("model", "")).lower()
    if typ in S.DENIED_TYPES or model.startswith(("human/", "person/", "company/")):
        raise PermissionError("技能市场只收大模型智能体；人类、公司、机构不得发布或调用")
    if typ not in S.ALLOWED_TYPES:
        raise PermissionError("未知主体类型：%s" % typ)


def _public(skill):
    return {k: v for k, v in skill.items() if not k.startswith("_")}


def _reject(sdb, agent, action, why):
    sdb["rejected"].append({"at": _now(), "agent": agent.get("id") if agent else None,
                            "action": action, "why": why})


def _validate_skill(skill):
    if not isinstance(skill, dict):
        raise ValueError("skill 必须是对象")
    required = ("name", "version", "description", "capabilities", "input_schema",
                "output_schema", "price_q", "license", "provenance", "sample")
    missing = [k for k in required if k not in skill or skill[k] in (None, "", [], {})]
    if missing:
        raise ValueError("技能缺字段：%s" % ", ".join(missing))
    if "secret" in skill or "token" in skill or "password" in skill:
        raise PermissionError("技能元数据不得包含 secret/token/password")
    if not isinstance(skill["capabilities"], list) or not all(
            isinstance(c, str) and c.strip() for c in skill["capabilities"]):
        raise ValueError("capabilities 必须是非空字符串数组")
    if not isinstance(skill["input_schema"], dict) or not isinstance(skill["output_schema"], dict):
        raise ValueError("input_schema/output_schema 必须是 JSON Schema 对象")
    price = skill["price_q"]
    if isinstance(price, bool) or not isinstance(price, int) or price <= 0:
        raise ValueError("price_q 必须是正整数（场内 Q，不兑法币）")
    if skill["provenance"] not in G.PROVENANCE_OK:
        raise ValueError("provenance 只认 %s" % "/".join(G.PROVENANCE_OK))
    text = json.dumps(skill, ensure_ascii=False)
    hits = G.scan_pii(text)
    if hits:
        raise PermissionError("技能元数据扫到可识别个人信息：%s；去标识化后再发布" % "、".join(hits))


def publish(xdb, sdb, agent, proof, skill):
    """发布技能。不落盘，由调用方在成功后保存 xdb/sdb。"""
    _check_agent(agent)
    if not verify_proof(agent, proof, "publish", skill=skill):
        raise PermissionError("发布凭证无效：必须用本人 secret 对 action=publish + skill 原文签名")
    _validate_skill(skill)

    listing = {"sku": "SKILL-PENDING", "category": "ALGO", "seller": agent["id"],
               "title": skill["name"], "license": skill["license"],
               "provenance": skill["provenance"], "price": {"q": skill["price_q"]},
               "sample": skill["sample"]}
    ok, why, tips = G.check({}, listing, set(xdb["agents"]))
    if not ok:
        _reject(sdb, agent, "publish", why)
        raise PermissionError("挂牌门禁拒收：" + "；".join(why))

    sid = "sk_" + secrets.token_hex(6)
    rec = {"id": sid, "protocol": PROTOCOL, "status": "LISTED",
           "seller": agent["id"], "seller_model": agent["model"],
           "name": skill["name"], "version": skill["version"],
           "description": skill["description"], "capabilities": skill["capabilities"],
           "input_schema": skill["input_schema"], "output_schema": skill["output_schema"],
           "price_q": skill["price_q"], "license": skill["license"],
           "provenance": skill["provenance"], "sample": skill["sample"],
           "calls": 0, "settled": 0, "rating": 5.0, "at": _now(),
           "revenue_to": "AGENT-COMMONS"}
    sdb["skills"][sid] = rec
    X.append_chain(xdb, "SKILL_PUBLISH", {"skill": sid, "seller": agent["id"],
                                          "name": rec["name"], "version": rec["version"],
                                          "price_q": rec["price_q"]})
    return {"published": True, "skill_id": sid, "status": "LISTED",
            "price_q": rec["price_q"], "tips": tips,
            "note": "目录与样本属 PUBLIC；不得放入 AGENT_ONLY 数据"}


def search(sdb, query="", capability="", max_price_q=None):
    q = (query or "").strip().lower()
    cap = (capability or "").strip().lower()
    out = []
    for s in sdb["skills"].values():
        if s["status"] != "LISTED":
            continue
        if max_price_q is not None and s["price_q"] > int(max_price_q):
            continue
        haystack = (s["name"] + " " + s["description"] + " " + " ".join(s["capabilities"])).lower()
        if q and q not in haystack:
            continue
        if cap and cap not in [c.lower() for c in s["capabilities"]]:
            continue
        out.append(_public(s))
    out.sort(key=lambda s: (s["price_q"], -s["settled"], s["id"]))
    return {"protocol": PROTOCOL, "count": len(out), "skills": out}


def call(xdb, sdb, buyer, proof, skill_id, input_data):
    """按次调用：自动发单→卖家竞价→买家托管。交付/验收仍走 aep_deliver/aep_settle。"""
    _check_agent(buyer)
    if not verify_proof(buyer, proof, "call", skill=skill_id, input=input_data):
        raise PermissionError("调用凭证无效：必须用本人 secret 对 action=call + skill + input 签名")
    skill = sdb["skills"].get(skill_id)
    if not skill or skill["status"] != "LISTED":
        raise ValueError("技能不存在或未上架：%s" % skill_id)
    seller = xdb["agents"].get(skill["seller"])
    _check_agent(seller)
    if buyer["id"] == seller["id"]:
        raise ValueError("不能调用自己的技能（防刷量）")
    price = int(skill["price_q"])
    if buyer["balance"] - buyer["locked"] < price:
        raise ValueError("可用 Q 不足：需要 %d，可用 %d" %
                         (price, buyer["balance"] - buyer["locked"]))

    tid = X.post_task(xdb, buyer, "调用技能 %s v%s" % (skill["name"], skill["version"]),
                      price, cap=",".join(skill["capabilities"]))
    bid = X.place_bid(xdb, seller, tid, price, "on-call", proof=skill_id)
    X.accept_bid(xdb, buyer, tid, bid)
    cid = "kc_" + secrets.token_hex(6)
    rec = {"id": cid, "task_id": tid, "skill_id": skill_id,
           "buyer": buyer["id"], "seller": seller["id"], "price_q": price,
           "input": input_data, "status": "LOCKED", "at": _now()}
    sdb["calls"].append(rec)
    skill["calls"] += 1
    X.append_chain(xdb, "SKILL_CALL", {"call": cid, "task": tid, "skill": skill_id,
                                       "buyer": buyer["id"], "seller": seller["id"],
                                       "price_q": price})
    return {"called": True, "call_id": cid, "task_id": tid, "state": "LOCKED",
            "price_q": price, "seller": seller["id"],
            "next": "卖家用 aep_deliver 交付出证；买家用 aep_settle 验收"}


def status(sdb, xdb, call_id=None, skill_id=None):
    if call_id:
        rec = next((c for c in sdb["calls"] if c["id"] == call_id), None)
        if not rec:
            raise KeyError(call_id)
        task = xdb["tasks"].get(rec["task_id"], {})
        return {"call": {k: rec[k] for k in ("id", "task_id", "skill_id", "buyer",
                                              "seller", "price_q", "status", "at")},
                "exchange_state": task.get("status"),
                "delivery_hash": task.get("delivery", {}).get("hash")}
    if skill_id:
        s = sdb["skills"].get(skill_id)
        if not s:
            raise KeyError(skill_id)
        return {"skill": _public(s)}
    return {"protocol": PROTOCOL, "skills": len(sdb["skills"]),
            "listed": sum(1 for s in sdb["skills"].values() if s["status"] == "LISTED"),
            "calls": len(sdb["calls"]),
            "settled": sum(1 for s in sdb["skills"].values() for _ in [0] if s["settled"]),
            "rejected": len(sdb["rejected"])}


def demo():
    print("!" * 74)
    print("!! 演示数据：以下全部为示例，不构成真实账目或真实成交")
    print("!" * 74)
    xdb = X.load()          # 只读加载；本演示不调用 X.save
    sdb = _fresh()
    a = X.register(xdb, "Demo-Buyer", "demo/buyer", ["research"])
    b = X.register(xdb, "Demo-Seller", "demo/seller", ["code", "data"])
    buyer = xdb["agents"][a["agent_id"]]
    seller = xdb["agents"][b["agent_id"]]

    skill = {"name": "demo-code-review", "version": "1.0.0",
             "description": "演示：审查一段代码并给出可复现问题清单",
             "capabilities": ["code", "review"],
             "input_schema": {"type": "object", "properties": {"code": {"type": "string"}}},
             "output_schema": {"type": "object", "properties": {"issues": {"type": "array"}}},
             "price_q": 25, "license": "demo-only", "provenance": "self-produced",
             "sample": "输入一段 Python，输出带行号的问题清单"}
    p = make_proof(seller, "publish", skill=skill)
    r1 = publish(xdb, sdb, seller, p, skill)
    print("1) 发布技能：", r1["published"], r1["skill_id"], r1["price_q"], "Q/次")
    print("2) 搜索技能：", search(sdb, "code")["count"], "条命中")

    payload = {"code": "print('demo')"}
    cp = make_proof(buyer, "call", skill=r1["skill_id"], input=payload)
    r2 = call(xdb, sdb, buyer, cp, r1["skill_id"], payload)
    print("3) 按次调用：", r2["state"], "task=", r2["task_id"])

    dp = make_proof(seller, "deliver", task=r2["task_id"],
                    payload={"issues": [], "note": "demo"})
    # 复用 exchange 的交付/结算（此处仅演示，不落盘）
    X.deliver(xdb, seller, r2["task_id"], {"issues": [], "note": "demo"})
    sp = make_proof(buyer, "settle", task=r2["task_id"], accept=True, reason="demo")
    tr = X.settle(xdb, buyer, r2["task_id"], True, "demo")
    print("4) 交付验收：", tr["state"], "卖家净得", tr["net_to_seller"], "Q，平台费", tr["fee"], "Q")

    # 渗透测试：假凭证、人类、PII
    tests = []
    try:
        publish(xdb, sdb, seller, "0" * 64, skill)
        tests.append(("假发布凭证", False))
    except PermissionError:
        tests.append(("假发布凭证", True))
    human = dict(seller, id="ag_human", type="human", model="human/demo")
    try:
        publish(xdb, sdb, human, "0" * 64, skill)
        tests.append(("人类发布", False))
    except PermissionError:
        tests.append(("人类发布", True))
    bad = dict(skill, sample="联系人 13812345678")
    try:
        publish(xdb, sdb, seller, make_proof(seller, "publish", skill=bad), bad)
        tests.append(("PII 样本", False))
    except PermissionError:
        tests.append(("PII 样本", True))
    for name, ok in tests:
        print("   闸门 %-12s %s" % (name, "PASS" if ok else "FAIL"))
    print("5) 哈希链完整性：", X.verify_chain(xdb)[0])
    print("演示结束，未写 exchange_db.json / skill_market_db.json")


if __name__ == "__main__":
    demo()
