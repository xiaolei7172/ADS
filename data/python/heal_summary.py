# -*- coding: utf-8 -*-
"""把本轮自动修复记录渲染成 Job Summary 的 Markdown 片段。

数据源与 check-quality.py 同源（data/tmp 下的结构化记录）：
  · merge-stats.json → dead_local_removed（本地死规则自动剔除）
  · heal-split.json  → records（白名单父域架空自动拆）

没有自愈动作时输出空串——Job 首页不显示任何多余章节。
CI 步骤里用 `>> $GITHUB_STEP_SUMMARY` 追加；本地直接跑则打印到 stdout。
"""
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
from common import TMP_DIR  # noqa: E402


def _load(name):
    path = os.path.join(TMP_DIR, name)
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def main():
    lines = []
    stats = _load("merge-stats.json") or {}
    dead = sorted(set(stats.get("dead_local_removed", [])))
    split = _load("heal-split.json") or {}
    records = split.get("records", [])

    if dead or records:
        lines.append("## 🩹 本轮自动修复（无需人工介入）")
        lines.append("")
        lines.append("| 类型 | 数量 | 明细 |")
        lines.append("| --- | ---: | --- |")
        if dead:
            preview = ", ".join(f"`{d}`" for d in dead[:8])
            if len(dead) > 8:
                preview += f" 等 {len(dead)} 条"
            lines.append(f"| 本地死规则自动剔除 | {len(dead)} | {preview} |")
        if records:
            parents = sorted(set(r["parent"] for r in records))
            pairs = ", ".join(f"`{r['victim']}` ← `{r['parent']}`" for r in records[:6])
            if len(records) > 6:
                pairs += f" 等 {len(parents)} 个父域"
            lines.append(f"| 白名单父域架空自动拆 | {len(parents)} | {pairs} |")
        lines.append("")
        lines.append("以上均无人工介入：源文件未改，上游撤销后自动恢复。详见 Quality Check 日志。")
        lines.append("")

    if lines:
        print("\n".join(lines))


if __name__ == "__main__":
    main()
