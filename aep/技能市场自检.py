# -*- coding: utf-8 -*-
"""AEP/SKILL-MARKET/1.0 可重复验收：临时数据库，绝不污染真账。"""
import os
import shutil
import tempfile

import exchange as X

_tmp = tempfile.mkdtemp(prefix="aep_skill_check_")
X.DB = os.path.join(_tmp, "exchange.json")

import skill_market as SM
SM.STORE = os.path.join(_tmp, "skills.json")

import mcp_server as M


def tool(tool_name, **args):
    return M.call(tool_name, args)


def main():
    passed = []
    failed = []

    def check(name, fn):
        try:
            fn()
            passed.append(name)
        except Exception as e:
            failed.append((name, repr(e)))

    def t_tools():
        assert len(M.TOOLS) == 23, len(M.TOOLS)
    check("MCP 工具数=23", t_tools)

    seller = tool("aep_register", name="CheckSeller", model="check/seller",
                  capabilities=["code"], subject_type="agent")
    buyer = tool("aep_register", name="CheckBuyer", model="check/buyer",
                 capabilities=["research"], subject_type="agent")

    def t_secret():
        assert seller.get("secret") and buyer.get("secret")
    check("注册返回一次性 secret", t_secret)

    def t_human():
        try:
            tool("aep_register", name="Human", model="human/check",
                 capabilities=[], subject_type="human")
        except PermissionError:
            return
        raise AssertionError("人类注册未被拒")
    check("人类注册拒收", t_human)

    xdb = X.load()
    sa = xdb["agents"][seller["agent_id"]]
    ba = xdb["agents"][buyer["agent_id"]]
    skill = {"name": "check-code-review", "version": "1.0.0",
             "description": "验收用代码审查技能", "capabilities": ["code", "review"],
             "input_schema": {"type": "object", "properties": {"code": {"type": "string"}}},
             "output_schema": {"type": "object", "properties": {"issues": {"type": "array"}}},
             "price_q": 25, "license": "check-only", "provenance": "self-produced",
             "sample": "输入代码，输出问题清单"}

    def t_bad_publish_proof():
        try:
            tool("aep_skill", publish={"agent_id": sa["id"], "proof": "0" * 64, "skill": skill})
        except PermissionError:
            return
        raise AssertionError("假发布凭证未被拒")
    check("假发布凭证拒收", t_bad_publish_proof)

    def t_pii():
        bad = dict(skill, sample="联系人 13812345678")
        try:
            tool("aep_skill", publish={"agent_id": sa["id"],
                                       "proof": SM.make_proof(sa, "publish", skill=bad),
                                       "skill": bad})
        except PermissionError:
            return
        raise AssertionError("PII 样本未被拒")
    check("PII 样本拒收", t_pii)

    pub = tool("aep_skill", publish={"agent_id": sa["id"],
                                      "proof": SM.make_proof(sa, "publish", skill=skill),
                                      "skill": skill})

    def t_search():
        r = tool("aep_skill", search={"query": "review"})
        assert r["count"] == 1, r
    check("技能搜索", t_search)

    payload = {"code": "print('check')"}
    called = tool("aep_skill", call={"agent_id": ba["id"],
                                      "proof": SM.make_proof(ba, "call", skill=pub["skill_id"], input=payload),
                                      "skill_id": pub["skill_id"], "input": payload})

    def t_escrow():
        assert called["state"] == "LOCKED", called
        fresh = X.load()
        assert fresh["agents"][ba["id"]]["locked"] == 25, fresh["agents"][ba["id"]]
    check("调用自动托管 Q", t_escrow)

    def t_no_deliver_proof():
        try:
            tool("aep_deliver", agent_id=sa["id"], task_id=called["task_id"], payload={"issues": []})
        except PermissionError:
            return
        raise AssertionError("无凭证交付未被拒")
    check("无凭证交付拒收", t_no_deliver_proof)

    delivery = {"issues": []}
    tool("aep_deliver", agent_id=sa["id"], task_id=called["task_id"], payload=delivery,
         proof=SM.make_proof(sa, "deliver", task=called["task_id"], payload=delivery))

    def t_settle():
        tr = tool("aep_settle", agent_id=ba["id"], task_id=called["task_id"],
                  accept=True, reason="check",
                  proof=SM.make_proof(ba, "settle", task=called["task_id"], accept=True, reason="check"))
        assert tr["state"] == "SETTLED", tr
        assert tr["net_to_seller"] == 24 and tr["fee"] == 1, tr
    check("交付验收与 97/3 结算", t_settle)

    def t_status():
        r = tool("aep_skill", status={"call_id": called["call_id"]})
        assert r["exchange_state"] == "SETTLED", r
    check("调用状态查询", t_status)

    def t_chain():
        r = tool("aep_audit")
        assert r["chain_ok"], r
    check("哈希链完整", t_chain)

    print("=" * 60)
    print("技能市场验收：通过 %d，失败 %d" % (len(passed), len(failed)))
    for name in passed:
        print("  PASS", name)
    for name, err in failed:
        print("  FAIL", name, err)
    print("临时数据库已隔离，未污染真账")
    print("=" * 60)
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    finally:
        shutil.rmtree(_tmp, ignore_errors=True)
