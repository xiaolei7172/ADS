# -*- coding: utf-8 -*-
"""来源体检的「主动下线 vs 意外消失」判定。

2026-12-11 事故：注释掉一个源（暂停合并）后，source-guard 把「基线里有、
本次产物没出现」一律判骤降熔断，导致暂停源反而让 CI 红。修复后用 dl.py
是否仍接线来区分：注释/移除 = 主动下线（跳过），仍接线却消失 = 真故障（熔断）。
"""
import importlib
import os
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "data" / "python"))
sg = importlib.import_module("source-guard")


class TestLoadActiveSources(unittest.TestCase):
    def test_real_dl_excludes_paused_source(self):
        active = sg.load_active_sources()
        self.assertIsNotNone(active, "应能从真实 dl.py 解析出活跃源")
        self.assertNotIn("hagezi Multi Normal", active, "已暂停的源不应在活跃清单")
        self.assertNotIn("OISD Big 拦截规则", active, "已暂停的源不应在活跃清单")
        self.assertIn("OISD 拦截规则", active, "仍在接线的源应在活跃清单")
        self.assertIn("hagezi 小米原生", active, "仍在接线的源应在活跃清单")

    def test_commented_line_not_counted(self):
        """行首被注释的源配置不算活跃。"""
        import tempfile
        src = (
            '{"url": "https://a", "name": "活跃源A"},\n'
            '    # {"url": "https://b", "name": "暂停源B"},\n'
            '  {"url": "https://c", "name": "活跃源C"},\n'
        )
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False,
                                         suffix=".py") as f:
            f.write(src)
            tmp = f.name
        try:
            active = sg.load_active_sources(tmp)
            self.assertEqual(active, {"活跃源A", "活跃源C"})
        finally:
            os.remove(tmp)


class TestClassifyGone(unittest.TestCase):
    BASE = {"源A": 100000, "源B": 200000, "源C": 50000}
    ACTIVE = {"源A", "源B", "源C"}

    def test_paused_source_is_retired_not_unexpected(self):
        """已注释的源（不在 active）从基线消失 = 主动下线，不熔断。"""
        retired, unexpected = sg.classify_gone(
            self.BASE, {"源A": 100000, "源B": 200000}, set(), {"源A", "源B"})
        self.assertEqual(retired, ["源C"])
        self.assertEqual(unexpected, [])

    def test_active_source_disappearing_is_unexpected(self):
        """仍接线的源（在 active）消失 = 真故障，必须熔断。"""
        retired, unexpected = sg.classify_gone(
            self.BASE, {"源A": 100000, "源B": 200000}, set(), self.ACTIVE)
        self.assertEqual(unexpected, ["源C"])
        self.assertEqual(retired, [])

    def test_failed_source_exempt(self):
        """标记下载失败的源不算消失（由 dl.py 失败闸门负责）。"""
        retired, unexpected = sg.classify_gone(
            self.BASE, {"源A": 100000, "源B": 200000}, {"源C"}, self.ACTIVE)
        self.assertEqual(unexpected, [])
        self.assertEqual(retired, [])

    def test_unparseable_active_falls_back_conservative(self):
        """active=None（解析不到 dl.py）时退化为全部告警，不静默放过。"""
        retired, unexpected = sg.classify_gone(
            self.BASE, {"源A": 100000, "源B": 200000}, set(), None)
        self.assertEqual(unexpected, ["源C"])
        self.assertEqual(retired, [])

    def test_no_gone_source(self):
        """所有基线源本次都出现，不告警。"""
        retired, unexpected = sg.classify_gone(self.BASE, self.BASE, set(), self.ACTIVE)
        self.assertEqual(retired, [])
        self.assertEqual(unexpected, [])


class TestRetiredAllowance(unittest.TestCase):
    """发布闸门扣除量：从上一版产物头精确数出下线源的净贡献。"""

    def test_counts_retired_source_only(self):
        """只数下线源，带 [tag] 的别名精确匹配。"""
        prev = (
            "!  76,664 条  hagezi Multi Normal [HaGeZi's Multi NORMAL]\n"
            "!  132,591 条  OISD Big 拦截规则 [oisd big]\n"
            "!    3,450 条  5460 [酷安广告规则]\n"
            "!    2,205 条  本地自定义规则\n"
        )
        n = sg.sum_retired_contribution(prev, {"hagezi Multi Normal"})
        self.assertEqual(n, 76664)

    def test_alias_not_mistaken_for_retired(self):
        """「5460 酷安」别名不应被当成下线源算进去。"""
        prev = "!    3,450 条  5460 [酷安广告规则]\n"
        n = sg.sum_retired_contribution(prev, {"hagezi Multi Normal"})
        self.assertEqual(n, 0)

    def test_empty_retired_set(self):
        prev = "!  76,664 条  hagezi Multi Normal [tag]\n"
        self.assertEqual(sg.sum_retired_contribution(prev, set()), 0)

    def test_retired_source_absent_from_head_yields_zero(self):
        """源暂停后产物头不再列它 → 扣除量为 0。

        旧版用 git show HEAD 读真实产物头并硬编码 hagezi 贡献数字
        （dns 70,079 / adblock 76,664）。单提交快照模型下产物头每天被
        CI 重写，源暂停后该行彻底消失，硬编码数字必然漂移导致 CI 红。
        改用合成 fixture，只验证「无下线源行 → 0」这一稳定语义。
        """
        head = (
            "!  132,591 条  OISD Big 拦截规则 [oisd big]\n"
            "!    2,205 条  本地自定义规则\n"
        )
        self.assertEqual(
            sg.sum_retired_contribution(head, {"hagezi Multi Normal"}), 0)

    def test_multi_source_head_counts_each_once(self):
        """多源产物头里下线源逐条精确计入，带 [tag] 别名不漏不重。"""
        head = (
            "!  76,664 条  hagezi Multi Normal [HaGeZi's Multi NORMAL]\n"
            "!  132,591 条  OISD Big 拦截规则 [oisd big]\n"
            "!    3,450 条  5460 [酷安广告规则]\n"
        )
        self.assertEqual(
            sg.sum_retired_contribution(
                head, {"hagezi Multi Normal", "OISD Big 拦截规则"}),
            76664 + 132591)


if __name__ == "__main__":
    unittest.main()
