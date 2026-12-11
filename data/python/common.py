# -*- coding: utf-8 -*-
"""
公共工具库：域名校验、白名单父子域匹配、路径定位。
供 data/python 下各脚本复用，保证「白名单判定」全流程只有一套逻辑。
"""
import os
import re
import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "../.."))
RULES_DIR = os.path.join(REPO_ROOT, "data", "rules")
TMP_DIR = os.path.join(REPO_ROOT, "data", "tmp")
MOD_DIR = os.path.join(REPO_ROOT, "data", "mod")

# 合法域名：字母数字连字符标签 + TLD
# TLD 允许两种形态：常规字母（2~24 位）与 punycode（xn--fiqs8s = .中国）。
# 旧规则只认纯字母，把 .中国/.公司 这类 IDN 域名整条丢掉（上游实测 63 条）。
RE_DOMAIN = re.compile(
    r"^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:[a-z]{2,24}|xn--[a-z0-9-]{2,})$",
    re.IGNORECASE,
)
# ||domain^
RE_BLOCK_DOMAIN = re.compile(r"^\|\|([a-zA-Z0-9.-]+)\^$")
# @@||domain^（含子域语义）
RE_ALLOW_DOMAIN = re.compile(r"^@@\|\|([a-zA-Z0-9.-]+)\^")

# 回环/本地主机名：混进拦截列表只会造成误杀
LOOPBACK_HOSTS = {
    "localhost", "localhost.localdomain", "local", "ip6-localhost",
    "ip6-loopback", "broadcasthost", "ip6-allnodes", "ip6-allrouters",
    "ip6-mcastprefix", "ip6-localnet",
}
RE_HOSTS_LINE = re.compile(r"^(?:0\.0\.0\.0|127\.0\.0\.\d+|::1?|fe80::)\s+(\S+)", re.I)


def valid_domain(d):
    """合法域名（不含通配符/端口/路径）"""
    return bool(d) and bool(RE_DOMAIN.match(d))


def normalize_tail_dot(line):
    """规范上游脏语法 ||domain.^ → ||domain^（末尾空标签等价于无尾点）。

    不规范化会让 merge 的白名单过滤用 line[2:-1] 取到带尾点的域，
    is_allowed('domain.') 匹配不到 → 本该放行的域漏进 adblock.txt，
    而 filter-dns 用 block_domain()（内部 strip('.')）能正确扣掉，
    两份产物对同一域判定不一致。管线入口统一规范化可消除该分歧。
    非 ||...^ 形态原样返回。
    """
    if line.startswith("||") and line.endswith(".^"):
        return line[:-2] + "^"
    return line


def block_domain(line):
    """||domain^ → 合法域名；其余返回 None"""
    m = RE_BLOCK_DOMAIN.match(line.strip())
    if not m:
        return None
    d = m.group(1).lower().strip(".")
    return d if valid_domain(d) else None


def allow_domain(line):
    """@@||domain^ → 合法域名；其余返回 None"""
    m = RE_ALLOW_DOMAIN.match(line.strip())
    if not m:
        return None
    d = m.group(1).lower().strip(".")
    return d if valid_domain(d) else None


def is_junk_hosts_line(line):
    """hosts 格式行：回环/本地主机名判为垃圾；指向正常域名的返回 False（保留）"""
    m = RE_HOSTS_LINE.match(line.strip())
    if not m:
        return False
    target = m.group(1).lower()
    if target in LOOPBACK_HOSTS:
        return True
    if "." not in target or target.replace(".", "").isdigit():
        return True  # localhost / 纯 IP 目标
    return False


def hosts_target(line):
    """
    hosts 拦截行（0.0.0.0 domain / 127.0.0.1 domain）→ 合法域名；否则 None。
    回环/本地主机名返回 None（is_junk_hosts_line 已处理，这里不重复）。
    """
    m = RE_HOSTS_LINE.match(line.strip())
    if not m:
        return None
    target = m.group(1).lower()
    if valid_domain(target):
        return target
    return None


def is_allowed(domain, allow_set):
    """
    白名单父子域匹配：@@||a.com^ 覆盖 a.com 及其全部子域。
    （原脚本只做全等匹配，不符合 AdGuard 白名单语义。）
    """
    parts = domain.split(".")
    for i in range(len(parts)):
        if ".".join(parts[i:]) in allow_set:
            return True
    return False


def build_allow_domains():
    """
    收集全部白名单域名：data/rules/allow.txt（远程合并结果）+ data/mod/whitelist.txt（本地）。
    供 filter-dns / qx / smartdns 等派生脚本统一使用。
    """
    allow = set()
    for path in (os.path.join(RULES_DIR, "allow.txt"),
                 os.path.join(MOD_DIR, "whitelist.txt")):
        if not os.path.exists(path):
            continue
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                d = allow_domain(line)
                if d:
                    allow.add(d)
    return allow


def count_valid_lines(path_or_text, is_path=True):
    """有效规则行数（跳过空行、!/# 注释、[Header] 标记行）"""
    if is_path:
        try:
            with open(path_or_text, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except OSError:
            return 0
    else:
        text = path_or_text
    n = 0
    for line in text.splitlines():
        s = line.strip()
        if s and not s.startswith(("!", "#", "[")):
            n += 1
    return n


def beijing_now():
    """北京时间（固定 UTC+8，无夏令时；不依赖 pytz）"""
    tz = datetime.timezone(datetime.timedelta(hours=8))
    return datetime.datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")


# ==========================================
# 自愈判定口径（merge / filter-dns / check-quality 共用一套）
# ==========================================
def read_local_allow():
    """本地白名单（data/mod/whitelist.txt）里的 DNS 纯域名集合。"""
    out = set()
    path = os.path.join(MOD_DIR, "whitelist.txt")
    if not os.path.exists(path):
        return out
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            d = allow_domain(raw.strip())
            if d:
                out.add(d)
    return out


def read_baseline():
    """已知且暂不处置的本地白名单父子域冲突（allow-conflicts.baseline）。"""
    out = set()
    path = os.path.join(MOD_DIR, "allow-conflicts.baseline")
    if not os.path.exists(path):
        return out
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            s = raw.split("!")[0].strip()
            if s:
                out.add(s.split()[0].lower())
    return out


def find_shadowed_parents(local_allow, blocked_domains, local_block, baseline=None):
    """找出被黑名单父域架空的白名单子域 → {白名单域: 架空它的父域}。

    单文件格式（dnsmasq/qx/surge/mihomo）无法表达「拦父域、放行子域」，
    @@||a.b.com^ 若父域 b.com 被整域拦，这条放行等于没写。

    口径与 check-quality 第 6 关完全一致：
      · 只看严格父域（range(1, len-1)，不含自身、不含 TLD）；
      · 父域在本地拦截表里 → 视为本地有意拦截，不算冲突；
      · baseline 里的人工已裁定「暂不处置」项跳过——自动修复不改变既有口径。
    """
    baseline = baseline or set()
    out = {}
    for d in sorted(local_allow):
        if d in baseline:
            continue
        parts = d.lower().split(".")
        for i in range(1, len(parts) - 1):
            parent = ".".join(parts[i:])
            if parent in local_block:
                break  # 本地明确要拦这个父域，视为有意，与 check-quality 一致
            if parent in blocked_domains:
                out[d] = parent
                break
    return out
