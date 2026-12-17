# -*- coding: utf-8 -*-
"""
从 adblock.txt 提取 DNS 拦截域名，生成 dns.txt。
改进点（相对旧版）：
  1. 【关键修复】旧版直接照抄所有 ||domain^，白名单在这里完全没生效——
     现在按父子域过滤白名单（@@||a.com^ 放行 a.com 及全部子域）；
  2. 域名合法性校验：通配符、端口、路径、非法字符一律不进 dns.txt；
  3. 全局去重（跨来源，先到先得），并输出统计；
  4. 【新增】dns.txt 按 adblock.txt 的来源分区输出：
     每个来源一个 "! 📋 规则来源：" 注释块，并在文件头部汇总各来源条数，
     与 adblock.txt 的来源标注保持一致，方便排查某条规则出自哪里。
"""
import os
import sys
import json
from collections import OrderedDict

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
from common import (RULES_DIR, MOD_DIR, TMP_DIR, block_domain, hosts_target,
                    build_allow_domains, is_allowed, beijing_now, valid_domain,
                    read_local_allow, read_baseline, find_shadowed_parents)

os.makedirs(RULES_DIR, exist_ok=True)

input_path = os.path.join(RULES_DIR, "adblock.txt")
output_path = os.path.join(RULES_DIR, "dns.txt")

print("正在从 adblock.txt 提取 DNS 规则（含白名单过滤 + 来源分区）...")

allow_set = build_allow_domains()
print(f"📊 白名单域名：{len(allow_set)} 个")

# 本地自定义规则豁免白名单过滤（用户明确意图，优先级最高）
local_block = set()
local_path = os.path.join(MOD_DIR, "adblock.txt")
if os.path.exists(local_path):
    with open(local_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            d = block_domain(line)
            if d:
                local_block.add(d)
print(f"📌 本地自定义拦截域（豁免白名单）：{len(local_block)} 个")

# ==========================================
# 第一遍：按来源分区提取域名
# ==========================================
# adblock.txt 的来源注释块形如：
#   ! ==============================================
#   ! 📋 规则来源：xxx
#   ! 📝 规则说明：yyy
#   ! 🔗 原始地址：zzz
#   ! ==============================================
# 遇到 "! 📋 规则来源：" 即开启新分区；其后到下一条规则之间的
# "! 📝/! 🔗/! ⚠️" 注释行并入该分区的头部注释。
SECTIONS = OrderedDict()   # 来源名 -> {"comments": [...], "domains": [...]}
current = None             # 当前分区名
pending_comments = []      # 当前分区的注释行（随第一条规则落位）

DEFAULT_SECTION = "（未标注来源的规则）"

seen = set()
invalid = 0
dup = 0

def ensure_section(name, comments):
    if name not in SECTIONS:
        SECTIONS[name] = {"comments": comments, "domains": []}
    return SECTIONS[name]

with open(input_path, "r", encoding="utf-8", errors="ignore") as fin:
    for raw in fin:
        line = raw.strip()
        if not line:
            continue
        if line.startswith(("!", "#", "[")):
            if line.startswith("! 📋 规则来源："):
                name = line.replace("! 📋 规则来源：", "").strip() or DEFAULT_SECTION
                current = name
                pending_comments = [line]
            elif current is not None and pending_comments:
                # 来源块内后续说明行（📝 说明 / 🔗 地址 / ⚠️ 优先级等）
                pending_comments.append(line)
            continue

        d = block_domain(line)
        if d is None:
            # hosts 格式（0.0.0.0 domain）同样转为域名，不白白丢掉
            d = hosts_target(line)
        if d is None:
            invalid += 1
            continue
        if d in seen:
            dup += 1
            continue
        seen.add(d)

        sec_name = current or DEFAULT_SECTION
        if current is None and not pending_comments:
            pending_comments = []
        sec = ensure_section(sec_name, pending_comments)
        pending_comments = []
        sec["domains"].append(d)

# ==========================================
# 第二遍：白名单过滤（本地自定义域豁免）
# ==========================================
kept, by_white = 0, 0
filtered_sections = OrderedDict()  # 来源名 -> 白名单过滤后的域名列表

for name, sec in SECTIONS.items():
    kept_here = []
    for d in sec["domains"]:
        if is_allowed(d, allow_set) and d not in local_block:
            by_white += 1
            continue
        kept_here.append(d)
    if kept_here:
        filtered_sections[name] = kept_here
        kept += len(kept_here)

# ==========================================
# 第三遍：父子域语义去重（拆父域清单豁免）
# ||parent^ 在 AdGuard/hosts 语义下覆盖全部子域，
# 若父域本身已保留，其子域规则即冗余，剔除。
# 注意必须在白名单过滤之后：若父域被白名单放行而子域没有，
# 子域必须保留。本地自定义域（用户明确意图）始终保留原文。
# ==========================================
# 拆父域：data/mod/split-parents.txt 收录「被本地白名单点名放行功能子域」的父域。
# 这类父域一旦整域进产物，单文件格式（dnsmasq/qx/surge/mihomo）无法表达
# 「拦父域但放行某个子域」，白名单子域即被架空（check-quality 第 6 关会熔断）。
# 处理：产物中不输出父域本身，其全部已收录子域照常保留（白名单子域已被
# 第二遍剔除），拦截粒度从整域细化到子域。hosts.txt 走精确匹配不受影响。
SPLIT_PATH = os.path.join(MOD_DIR, "split-parents.txt")
split_parents = set()
if os.path.exists(SPLIT_PATH):
    with open(SPLIT_PATH, "r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            s = raw.split("!")[0].strip().lower()
            if s:
                split_parents.add(s)
if split_parents:
    print(f"🪓 拆父域清单：{len(split_parents)} 个（data/mod/split-parents.txt），"
          f"产物中以子域替代整域")

kept_all = set()
for doms in filtered_sections.values():
    kept_all.update(doms)

# ==========================================
# 🩹 自愈：白名单子域被父域架空 → 运行时自动拆父域
# 过去上游某天新下发一个父域整域拦（如 pull.yximgs.com），就会架空本地
# 白名单点名放行的功能子域，check-quality 第 6 关熔断、中断日更等人处理。
# 现在在产物生成阶段用同一套口径检测并即时拆父域：产物中不输出父域、
# 保留其全部子域（白名单子域已在第二遍剔除），单文件格式放行恢复生效。
#
# 关键：只改内存里的 split_parents，不写 data/mod/split-parents.txt ——
# 上游撤掉该父域规则后自动拆失效、整域拦截自动恢复，无需人工回滚。
# baseline 里人工裁定「暂不处置」的冲突跳过，不改变既有口径。
# local_block 里本地明确要拦的父域跳过（视为有意，与 check-quality 一致）。
# ==========================================
_shadowed = find_shadowed_parents(
    read_local_allow(), kept_all, local_block, read_baseline())
auto_split_records = []
for _victim, _parent in sorted(_shadowed.items()):
    if _parent not in split_parents:
        split_parents.add(_parent)
        auto_split_records.append({"parent": _parent, "victim": _victim})
if auto_split_records:
    print(f"🩹 白名单父域架空自愈：运行时自动拆 {len(set(r['parent'] for r in auto_split_records))} 个父域"
          f"（不写源文件，上游撤销后自动恢复）：")
    for _r in auto_split_records[:10]:
        print(f"     {_r['victim']} ← 父域 {_r['parent']} 已从产物剔除")

# 折叠前的完整域名集（已白名单过滤 + 跨来源去重）留给 hosts.py：
# hosts 只能精确匹配，若跟着 dns.txt 一起折叠，被折叠掉的子域就永远拦不到了。
# 写 data/tmp 而非 data/rules，避免多一份对外发布的产物。
UNFOLDED_PATH = os.path.join(os.path.dirname(RULES_DIR), "tmp", "dns-unfolded.txt")
UNFOLDED_META = os.path.join(os.path.dirname(RULES_DIR), "tmp", "dns-unfolded.meta.json")
try:
    os.makedirs(os.path.dirname(UNFOLDED_PATH), exist_ok=True)
    with open(UNFOLDED_PATH, "w", encoding="utf-8", newline="\n") as f:
        for doms in filtered_sections.values():
            for d in doms:
                f.write(f"||{d}^\n")
    # 契约文件：hosts.py 靠它确认「折叠前域名集确实由本次管线生成」。
    # 旧实现是隐式契约——dl.py 开头 rmtree(tmp)，hosts.py 找不到就静默退回折叠版，
    # 于是发布一份子域覆盖不完整的 hosts.txt 而没人发现。
    with open(UNFOLDED_META, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"count": len(kept_all), "generated": beijing_now()}, f, ensure_ascii=False)
    print(f"📦 折叠前域名集已落盘：{UNFOLDED_PATH}（{len(kept_all)} 条，供 hosts.txt 覆盖子域）")
except OSError as e:
    print(f"⚠️ 折叠前域名集写入失败：{e}")

def has_ancestor(d, pool):
    parts = d.split(".")
    for i in range(1, len(parts) - 1):
        if ".".join(parts[i:]) in pool:
            return True
    return False

collapsed = 0
split_out = 0
per_source_kept = OrderedDict()
chunks = []          # 分区正文先攒在内存里：5 MB 文字，换掉「写完读回再重写」的两轮 IO

HEAD_LINES = (
    "! 本文件由 filter-dns.py 从 adblock.txt 提取（项目：天影规则聚合）",
    "! 已应用：白名单父子域过滤 + 父子域语义去重",
    "! 各来源分区见下（与 adblock.txt 的来源标注一致）",
)

for name, doms in filtered_sections.items():
    final_doms = []
    # 拆父域的父域不参与折叠判定：其子域不再视为被覆盖，照常保留到各自来源分区
    collapse_pool = kept_all - split_parents
    for d in doms:
        if d not in local_block and has_ancestor(d, collapse_pool):
            collapsed += 1
            continue
        if d in split_parents:
            split_out += 1
            continue
        final_doms.append(d)
    if not final_doms:
        continue  # 该来源规则全部冗余/被放行，不输出空分区
    per_source_kept[name] = len(final_doms)

    buf = ["\n! ==============================================\n"]
    for c in SECTIONS[name]["comments"]:
        buf.append(f"{c}\n")
    buf.append(f"! 📊 本区规则：{len(final_doms)} 条\n")
    buf.append("! ==============================================\n")
    for d in final_doms:
        buf.append(f"||{d}^\n")
    chunks.append("".join(buf))

# 来源统计不再写进文件：title.py 会在表头生成同内容的「☑ 规则来源统计」块
# （降序 + 千分位），这里再写一份「来源汇总」会造成头部两段重复（2026-11-13 实测）。
# 各来源条数仍打印到 CI 日志（见文件末尾），排查用途不受影响。
summary_text = ""

body = "".join(chunks)
# 与旧版切分点对齐：旧实现把第一个分区的前导空行算进头部，这里显式补回
head_text = "".join(f"{line}\n" for line in HEAD_LINES)
out = head_text + "\n" + summary_text + (body[1:] if body else "")
with open(output_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(out)

kept_final = sum(per_source_kept.values())
print(f"✅ DNS 规则提取完成！已生成 → {output_path}")
print(f"📊 最终保留 {kept_final} 条（{len(per_source_kept)} 个来源）| 白名单放行 {by_white} 条 | 跨来源重复 {dup} 条 | 父子域冗余剔除 {collapsed} 条 | 拆父域移除 {split_out} 条 | 非法/跳过 {invalid} 条")
for name, n in per_source_kept.items():
    print(f"   · {n:>7} 条  {name}")

# 🩹 自愈记录落盘：check-quality 用它在闸门里「报告」而非熔断，CI 摘要展示。
# merge.py 先写 heal-dead.json（本地死域），这里续写 heal-split.json（自动拆父域）。
# 两个文件都在 data/tmp（已被 gitignore），不进产物、不触发 push 循环。
if auto_split_records:
    try:
        os.makedirs(TMP_DIR, exist_ok=True)
        with open(os.path.join(TMP_DIR, "heal-split.json"), "w", encoding="utf-8") as _hf:
            json.dump({"generated": beijing_now(), "records": auto_split_records},
                      _hf, ensure_ascii=False, indent=1)
    except OSError as _e:
        print(f"⚠️ 自愈记录写入失败（不影响产物）：{_e}")

# ==========================================
# DNS 黑白合集（dns-combo.txt）：一条订阅完成 DNS 拦截+放行
# ==========================================
# 背景：AdGuard 全家桶的黑白合集 combo.txt = adblock.txt + allow.txt 内联，
# 但 DNS 客户端（AdGuard Home 仅 DNS / mosdns / smartdns 等）用的是 dns.txt，
# 它和 allow.txt 是两条独立订阅，用户还要分头填。这里产出 DNS 版合集：
#   dns.txt 正文（已过滤白名单的 ||domain^ DNS 拦截）
#   + 末尾内联「DNS 层可直接生效」的 @@ 纯域名白名单
# AdGuard 系 DNS 解析中 @@ 优先于拦截，误杀放行照常生效 → 一条订阅搞定黑白。
#
# ⚠️ 关键：内联白名单必须用【严格整行纯域名】口径 ^@@||domain^$，
#    不能用 common.allow_domain()——后者正则无结尾锚点，会把
#    @@||126.net^$domain=xxx 这类「只在某站点下放行」的规则误抽成
#    @@||126.net^（DNS 全局放行），把 doubleclick.net 等真广告域也放掉。
#    严格口径只收整行就是 @@||domain^ 的纯域名（实测约 3647 条），
#    路径级 / $domain= / 正则 / 通配行 DNS 客户端本就用不了，一律不内联。
import re as _re_combo
_RE_DNS_ALLOW = _re_combo.compile(r"^@@\|\|([a-zA-Z0-9.-]+)\^$")
_dns_combo_allow = []
_seen_dns_allow = set()
_allow_path = os.path.join(RULES_DIR, "allow.txt")
if os.path.exists(_allow_path):
    with open(_allow_path, "r", encoding="utf-8", errors="ignore") as _af:
        for _raw in _af:
            _m = _RE_DNS_ALLOW.match(_raw.strip())
            if not _m:
                continue
            _d = _m.group(1).lower().strip(".")
            if _d and valid_domain(_d) and _d not in _seen_dns_allow:
                _seen_dns_allow.add(_d)
                _dns_combo_allow.append(f"@@||{_d}^")

_dns_combo_header = [
    "! ======================================================================",
    "! 📌 天影规则聚合 · DNS 黑白合集（一条订阅搞定 DNS 拦截+放行）",
    "! 📝 上半部分是 DNS 拦截规则（||domain^，已过滤白名单）",
    "! 📝 文件末尾的 @@ 行是白名单放行，AdGuard 系 DNS 中 @@ 优先于拦截",
    "! 📝 本文件 = dns.txt + DNS 层纯域名白名单内联，无需再分开订 allow",
    "! 📝 仅内联整行纯域名白名单；路径级/$domain=/正则规则 DNS 客户端用不了，不内联",
    "! 🌐 项目地址：https://github.com/xiaolei7172/ADS",
    "! ======================================================================",
]
# out 是本次写出的 dns.txt 全文（含 filter-dns 自己的头注释），原样作为黑名单正文，
# 确保合集拦截区与 dns.txt 逐行等价；title.py 只处理白名单表，不碰本文件。
_dns_combo = _dns_combo_header + out.rstrip("\n").splitlines() + [
    "",
    "! ======================================================================",
    f"! 📋 以下为内联 DNS 白名单（@@ 放行，纯域名），共 {len(_dns_combo_allow)} 条",
    "! ======================================================================",
] + _dns_combo_allow
_dns_combo_path = os.path.join(RULES_DIR, "dns-combo.txt")
with open(_dns_combo_path, "w", encoding="utf-8", newline="\n") as _f:
    _f.write("\n".join(_dns_combo) + "\n")
print(f"📊 DNS 黑白合集：dns-combo.txt（DNS 拦截 {kept_final} 条 + 内联纯域名白名单 "
      f"{len(_dns_combo_allow)} 条，一条订阅完成 DNS 黑白放行）")
