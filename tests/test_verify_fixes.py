# -*- coding: utf-8 -*-
"""verify-fixes 判定语义单测：漂移降级 / 误杀熔断 / 格式不一致 / 死域跳过。

2026-12-08 把「期望拦却一致放」从硬断言降级为警告（超过上限仍熔断）。
这段逻辑直接决定日更会不会被上游漂移卡住：改判反了要么天天误红，
要么真事故（源站返半截、十万条规则消失）被静默放过——所以必须有单测钉住。
判定函数 evaluate() 是纯函数（不读文件、不联网），这里注入假数据即可离线跑。
"""
import importlib
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "data", "python"))

# 文件名带连字符，不能直接 import 语句，只能走 importlib
vf = importlib.import_module("verify-fixes")

SUFFIX = ["dns.txt"]
EXACT = ["hosts.txt"]


def make_sets(blocked=(), exact=()):
    """构造 sets 字典：(精确集合, 后缀集合) 二元组。"""
    sets = {f: (set(), set()) for f in SUFFIX + EXACT}
    sets["dns.txt"] = (set(), set(blocked))
    sets["hosts.txt"] = (set(exact), set())
    return sets


def run(cases, sets, dead=(), nxdom=False, drift_max=vf.DRIFT_WARN_MAX,
        suffix=SUFFIX, exact=EXACT):
    return vf.evaluate(cases, sets, suffix, exact, set(dead),
                       lambda d: nxdom, drift_max=drift_max)


class TestDriftDowngrade(unittest.TestCase):
    """期望拦却一致放：域还活着 → 警告；成片消失 → 熔断。"""

    def test_single_drift_is_warning_not_failure(self):
        rows, fails, skipped, drift = run(
            [("ad.example.com", True, "广告位")], make_sets())
        self.assertEqual(fails, 0)
        self.assertEqual(rows[0]["status"], "drift")
        self.assertEqual(len(drift), 1)
        self.assertEqual(skipped, [])

    def test_drift_at_limit_still_passes(self):
        cases = [(f"ad{i}.example.com", True, "") for i in range(6)]
        _, fails, _, drift = run(cases, make_sets(), drift_max=6)
        self.assertEqual(len(drift), 6)
        self.assertEqual(fails, 0)

    def test_drift_over_limit_trips_breaker(self):
        cases = [(f"ad{i}.example.com", True, "") for i in range(7)]
        _, fails, _, drift = run(cases, make_sets(), drift_max=6)
        self.assertEqual(len(drift), 7)
        self.assertEqual(fails, 1)      # 只惩罚超出的部分，不是整批算失败

    def test_drift_default_threshold(self):
        self.assertEqual(vf.DRIFT_WARN_MAX, 6)


class TestHardFailures(unittest.TestCase):
    """以下四类是「必须红」的，降级规则不得把它们吞掉。"""

    def test_expected_allow_but_blocked_fails(self):
        rows, fails, _, _ = run(
            [("api.example.com", False, "功能域")], make_sets(blocked={"api.example.com"}))
        self.assertEqual(rows[0]["status"], "fail")
        self.assertEqual(fails, 1)

    def test_hosts_exact_block_on_allow_case_fails(self):
        # 🩹 放行用例被 hosts 精确拦截 = 误杀，必须失败。
        # 原实现只比对 suffix_res，精确格式误拦被判 ok（12-09 审查发现的缺口）。
        rows, fails, _, _ = run(
            [("api.example.com", False, "功能域被 hosts 误拦")],
            make_sets(exact={"api.example.com"}))
        self.assertEqual(rows[0]["status"], "fail")
        self.assertEqual(fails, 1)
        self.assertIn("拦", rows[0]["res"])

    def test_format_inconsistency_fails(self):
        # 两个后缀格式，一个拦、一个放 → 不是漂移，是格式事故
        sets = {
            "dns.txt": (set(), {"x.example.com"}),
            "adblock.txt": (set(), set()),
            "hosts.txt": (set(), set()),
        }
        rows, fails, _, drift = run(
            [("x.example.com", True, "")], sets,
            suffix=["dns.txt", "adblock.txt"], exact=["hosts.txt"])
        self.assertEqual(rows[0]["status"], "fail")
        self.assertEqual(fails, 1)
        self.assertEqual(drift, [])

    def test_format_inconsistency_on_allow_case_fails(self):
        # 期望「放」，但某格式拦了 → 误杀 + 不一致，必须失败（不能算漂移）
        sets = {
            "dns.txt": (set(), set()),
            "adblock.txt": (set(), {"api.example.com"}),
            "hosts.txt": (set(), set()),
        }
        rows, fails, _, _ = run(
            [("api.example.com", False, "")], sets,
            suffix=["dns.txt", "adblock.txt"], exact=["hosts.txt"])
        self.assertEqual(rows[0]["status"], "fail")
        self.assertEqual(fails, 1)


class TestDeadSkipping(unittest.TestCase):
    """死域按计划跳过：不算失败，也不该混进漂移警告。"""

    def test_deadlist_skips(self):
        rows, fails, skipped, drift = run(
            [("dead.example.com", True, "已死")], make_sets(), dead={"dead.example.com"})
        self.assertEqual(fails, 0)
        self.assertEqual(rows[0]["status"], "dead")
        self.assertEqual(rows[0]["how"], "dead.txt")
        self.assertEqual(len(skipped), 1)
        self.assertEqual(drift, [])

    def test_parent_dead_covers_subdomain(self):
        # dead.txt 存的是父域，子域用例同样按死域处理
        _, fails, skipped, _ = run(
            [("ad.dead.example.com", True, "")], make_sets(), dead={"dead.example.com"})
        self.assertEqual(fails, 0)
        self.assertEqual(len(skipped), 1)

    def test_live_nxdom_skipped_after_probe(self):
        # 不在 dead.txt、但现场双 DNS 判死 → 跳过（how 要标现场探测）
        rows, fails, skipped, drift = run(
            [("gone.example.com", True, "")], make_sets(), nxdom=True)
        self.assertEqual(fails, 0)
        self.assertEqual(rows[0]["status"], "dead")
        self.assertEqual(rows[0]["how"], "现场双 DNS")
        self.assertEqual(len(skipped), 1)
        self.assertEqual(drift, [])


class TestGoodPath(unittest.TestCase):
    def test_expected_block_hit_ok(self):
        rows, fails, _, _ = run(
            [("ad.example.com", True, "")], make_sets(blocked={"ad.example.com"}))
        self.assertEqual(rows[0]["status"], "ok")
        self.assertEqual(fails, 0)

    def test_expected_allow_ok(self):
        rows, fails, _, _ = run([("api.example.com", False, "")], make_sets())
        self.assertEqual(rows[0]["status"], "ok")
        self.assertEqual(fails, 0)

    def test_hosts_exact_miss_marked_but_not_failed(self):
        # hosts 只精确匹配：父域在场时子域显示「放†」，但不算失败（格式限制）
        rows, fails, _, _ = run(
            [("ad.example.com", True, "")],
            make_sets(blocked={"example.com"}))
        self.assertEqual(rows[0]["status"], "ok")
        self.assertIn("放†", rows[0]["res"])
        self.assertEqual(fails, 0)


if __name__ == "__main__":
    unittest.main()
