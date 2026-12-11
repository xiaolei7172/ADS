# -*- coding: utf-8 -*-
"""文档一致性：README 声明的源数必须与 dl.py 实际接线数一致。

2026-12-08 审查发现首屏还写着「29 路上游」，而 dl.py 已接 31 路——
接入新源时改了正文、漏了首屏，人肉同步必然漂移。数字型声明交给 CI 守。
"""
import os
import pathlib
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = pathlib.Path(ROOT) / "data" / "python" / "dl.py"
README = pathlib.Path(ROOT) / "README.md"


def source_counts():
    """从 dl.py 数出（拦截源数, 白名单源数）。"""
    text = DL.read_text(encoding="utf-8")
    adblock = re.search(r"adblock_rules = \[(.*?)\n\]", text, re.S).group(1)
    allow = re.search(r"allow_rules = \[(.*?)\n\]", text, re.S).group(1)
    # 每条源是 {"url": ..., "name": ...}，数 url 键即可
    return len(re.findall(r'\{"url"', adblock)), len(re.findall(r'\{"url"', allow))


def readme_counts():
    text = README.read_text(encoding="utf-8")
    subtitle = int(re.search(r"(\d+) 路上游聚合", text).group(1))
    total, block, white = map(int, re.search(
        r"(\d+) 路上游（(\d+) 拦截 \+ (\d+) 白名单）", text).groups())
    head_block = int(re.search(r"### 🔴 拦截规则（(\d+) 路）", text).group(1))
    head_white = int(re.search(r"### 🟢 白名单规则（(\d+) 路", text).group(1))
    return subtitle, total, block, white, head_block, head_white


class TestReadmeSourceCounts(unittest.TestCase):
    def test_counts_match_dl(self):
        ab, al = source_counts()
        subtitle, total, block, white, head_block, head_white = readme_counts()
        self.assertEqual(block, ab, "README 正文的「拦截」源数与 dl.py 不一致")
        self.assertEqual(white, al, "README 正文的「白名单」源数与 dl.py 不一致")
        self.assertEqual(total, ab + al, "README 总源数应等于拦截 + 白名单")
        self.assertEqual(subtitle, ab + al, "README 首屏「N 路上游聚合」已过时")
        self.assertEqual(head_block, ab, "拦截表格标题的「N 路」已过时")
        self.assertEqual(head_white, al, "白名单表格标题的「N 路」已过时")


if __name__ == "__main__":
    unittest.main()
