#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证 8 种拦截产物对同一域名的判定是否一致。

解析器统一来自 formats.py（与生成器、质量闸门共用同一份 reader）：
以前这里是 11 种格式各写一套正则，生成器认为写对了、校验器认为没问题、
客户端却读不了——dnsmasq 的 address= 就是这么漏掉的。

共用 reader 的代价是「两边一起错也会一起绿」，所以另有两道外部锚点：
  · tests/fixtures/ 的 golden 文件——锁死产物字节，写读同步改才能过；
  · 本脚本对解析失败行计数——读不懂的行不再被静默丢掉。

判定分级（2026-12-08 重构，根治上游漂移导致的间歇熔断）--------------------------------
本脚本核验的是「格式一致性」与「解析完整性」，不是「内容正确性」：
  · 格式不一致（8 种产物判定不同）→ 失败：这是 qx 漏拦子域那类真事故；
  · 期望「放」却被任一格式「拦」（误杀功能域）→ 失败：白屏/裂图/登录失败
    （含 hosts 精确匹配——漏掉它正是 12-09 审查发现的闸门缺口）；
  · 解析失败行 → 失败：reader 与 writer 漂移；
  · 期望「拦」却一致「放」→ 警告，不失败：上游每天增删规则是常态，
      某个广告域被上游移除拦截只是「少拦一条」，既非格式事故也非功能故障。
      历史上把这类用例写死成强断言，导致 11-30 / 12-01 / 12-02 / 12-08 反复熔断
      （383beb5 只补了「域名已死」场景，覆盖不到「域名活着但上游删了规则」）。
      「内容正确性」由 check-quality.py 的关键功能域闸门 + 规则本身负责，不在此处。
  兜底：若「期望拦却一致放」的用例数超过 DRIFT_WARN_MAX，视为大面积上游故障，仍熔断。
"""
import os
import socket
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import RULES_DIR, MOD_DIR, block_domain  # noqa: E402
from formats import FORMATS, BY_NAME  # noqa: E402

R = Path(RULES_DIR)


def load_dead(path=None):
    """读取死规则清单（默认 data/mod/dead.txt），返回小写域名集合。

    死规则清单：域名已 NXDOMAIN（probe-dead.py 双服务器确认），merge.py 已把
    对应上游规则剔除。期望「拦」的用例若命中它，属于计划内清理而不是回归——
    跳过并在末尾列出。这不是放宽标准：留一条指向不存在域名的规则，
    拦截效果为零，断言它「必须被拦」只是在锁死一条死规则。
    """
    p = Path(path) if path else Path(MOD_DIR) / "dead.txt"
    dead = set()
    if p.exists():
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if s and not s.startswith(("!", "#")):
                    dead.add(s.lower())
    return dead


def in_dead(dom, dead):
    parts = dom.lower().split(".")
    return any(".".join(parts[i:]) in dead for i in range(len(parts)))


def _rcode(name, server, timeout=3):
    """最小 UDP DNS A 查询，返回 RCODE；超时/异常返回 None。"""
    qname = b"".join(bytes([len(p)]) + p.encode() for p in name.split(".")) + b"\x00"
    pkt = b"\xab\xcd\x01\x00\x00\x01" + b"\x00" * 6 + qname + b"\x00\x01\x00\x01"
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    try:
        s.sendto(pkt, (server, 53))
        data, _ = s.recvfrom(512)
        return data[3] & 0x0F
    except Exception:
        return None
    finally:
        s.close()


def is_nxdom(dom):
    """与 probe-dead.py 同口径：两台 DNS 均返回 RCODE=3 才判死。

    dead.txt 由每周探测全量重写，只收录「探测时仍在拦截清单里」的域。
    用例域可能在两次探测之间被上游主动清理（ad.360.cn 即此类），
    此时它既不在 dead.txt、也不在任何产物里，静态清单无法覆盖。
    任一查询失败一律返回 False——宁可保留告警，也不掩盖真实漏拦。
    """
    return _rcode(dom, "223.5.5.5") == 3 and _rcode(dom, "119.29.29.29") == 3


# 期望「拦」却一致「放」的容忍上限：个别域被上游移除拦截是常态（警告），
# 但超过这个数说明可能是大批规则同时消失（源站返半截/集体清理），仍按事故熔断。
DRIFT_WARN_MAX = 6

# 白名单产物（smartdns-whitelist.conf）语义相反，不参与一致性比对
BLOCK_FORMATS = [f for f in FORMATS if f.source != "allow"]


def parse(name):
    """返回 (精确集合, 后缀集合, 解析失败行数)。

    后缀集合 = ||x^ / DOMAIN-SUFFIX / address /x/ / '+.x'（覆盖子域）；
    精确集合 = hosts 的 0.0.0.0 行——`0.0.0.0 a.b.com` 不会拦 x.a.b.com，
    必须归 exact，否则会误判 hosts 与 dns.txt 等价。

    第 3 项是「既不是表头、也读不出域名」的行数。以前这些行被 `continue` 静默吞掉，
    一旦 reader 与产物对不上（有人手改了格式、或 writer 改了没同步 reader），
    整个文件会被大量丢弃、判定全变"放"，报错却指向"用例不符"而不是"解析失败"。
    """
    fmt = BY_NAME.get(name)
    exact, suffix = set(), set()
    bad = 0
    for line in (R / name).read_text(encoding="utf-8", errors="ignore").splitlines():
        t = line.strip()
        if not t or t.startswith(("!", "#", "[", "//")) or t == "payload:":
            continue
        if name == "dns.txt":
            d = block_domain(t)
        else:
            d = fmt.read(t) if fmt else None
        if not d:
            bad += 1
            continue
        if fmt is not None and not fmt.suffix:
            exact.add(d)
        else:
            suffix.add(d)
    return exact, suffix, bad


def hit(rule_sets, dom):
    """精确类型（DOMAIN / hosts 的 0.0.0.0 行）只认完全相等的域名；
    后缀类型（||x^ / DOMAIN-SUFFIX / address /x/ / '+.x'）才沿父域链匹配。
    旧实现让 exact 也走父域链，把 hosts 和旧版 DOMAIN 规则当成了后缀匹配，
    掩盖了"精确匹配格式拦不住折叠子域"的真实差异。"""
    exact, suffix = rule_sets[0], rule_sets[1]
    if dom in exact:
        return True, dom
    parts = dom.split(".")
    chain = [".".join(parts[i:]) for i in range(len(parts) - 1)]
    for c in chain:
        if c in suffix:
            return True, c
    return False, None


SUFFIX_FILES = ["dns.txt"] + [f.name for f in BLOCK_FORMATS if f.suffix]
# hosts 只能精确匹配：`0.0.0.0 a.b.com` 拦不到 x.a.b.com，
# 而 dns.txt 做了父子域折叠（父域存在即删子域），所以 hosts 天然覆盖不全。
# 它单独核对，不一致但"父域已列出"时标注 †，不计失败——这是格式限制，不是管线 bug。
EXACT_FILES = [f.name for f in BLOCK_FORMATS if not f.suffix]
FILES = SUFFIX_FILES + EXACT_FILES
CASES = [
    # (域名, 期望: True=拦 False=不拦, 说明)
    ("luckycat.bytedance.com", False, "字节金币发奖"),
    ("api5-normal-lf.fqnovel.com", False, "番茄小说内容API"),
    ("api.fqnovel.com", False, "番茄小说通用API"),
    ("tnc3-aliec2.bytedance.com", False, "字节配置下发"),
    ("tnc3-alisc2.bytedance.com", False, "字节配置下发"),
    ("scc.bytedance.com", False, "字节安全合规"),
    ("microapp.bytedance.com", False, "字节小程序容器"),
    ("uc.ucweb.com", False, "UC 入口"),
    ("u3.ucweb.com", False, "UC 资源集群"),
    ("safe.ucweb.com", False, "UC 网址安全"),
    ("wap3.ucweb.com", False, "UC WAP 门户"),
    ("ucweb.com", False, "UC 根域"),
    ("bytedance.com", False, "字节根域"),
    ("mssdk.bytedance.com", True, "字节 SDK 埋点"),
    ("dm.bytedance.com", True, "字节数据平台"),
    ("log3-applog-lf.fqnovel.com", True, "番茄日志埋点"),
    ("frontier100-toutiao-lf.fqnovel.com", True, "番茄埋点"),
    ("v6-novelapp.fqnovelvod.com", False, "番茄视频CDN（2026-11 改判：与 v3/v5/v9/v26 同族放行）"),
    ("adtrack.ucweb.com", True, "UC 广告追踪"),
    ("ucads.ucweb.com", True, "UC 广告"),
    ("union.ucweb.com", True, "UC 广告联盟"),
    ("insight.ucweb.com", True, "UC 统计"),
    ("px-intl.ucweb.com", True, "UC 国际广告"),
    ("ads3-normal-hl.zijieapi.com", True, "番茄广告计费"),
    # —— 2026-11-01 体检修复：大厂主域整杀 / 白名单放行广告 ——
    ("360.cn", False, "360 公司主域（原被 1007-Hosts 整域拦）"),
    ("2345.com", False, "2345 主域"),
    ("wechat.com", False, "微信国际版主域"),
    ("dns.wechat.com", False, "微信国际版 DNS"),
    ("u.wechat.com", False, "微信国际版业务域"),
    ("appstore.360.cn", False, "360 应用商店"),
    ("jiagu.360.cn", False, "360 加固服务"),
    ("mcloud.360.cn", False, "360 云服务"),
    ("ad.360.cn", True, "360 广告"),
    ("pop.360.cn", True, "360 弹窗推广"),
    ("union.360.cn", True, "360 广告联盟"),
    ("gamead.360.cn", True, "360 游戏广告"),
    ("ssp.2345.com", True, "2345 广告交易"),
    ("c-adx.2345.com", True, "2345 广告交易"),
    ("ad.doubleclick.net", True, "Google DART 广告（原被白名单放行）"),
    ("v6-reading-ad.qznovelvod.com", True, "番茄阅读页广告（原被放行）"),
    # —— 2026-11-01 下午：红果短剧 / 番茄小说播放链路 ——
    ("api5-normal-sinfonlinea.fqnovel.com", False, "红果搜索 API（hongguoTV 逆向实锤）"),
    ("api5-normal-sinfonlineb.fqnovel.com", False, "红果播放 API"),
    ("v5-hl-h-hw.douyinvod.com", False, "视频节点(华为云)，上游 v* 通配放行的 DNS 层落实"),
    ("v96.douyinvod.com", False, "视频节点"),
    ("v6-novelapp.fqnovelvod.com", False, "番茄视频 CDN，对齐 v3/v5/v9/v26"),
    ("lf-fe.fqnovelstatic.com", False, "番茄 H5 前端静态资源"),
    ("lf3-reading.fqnovelstatic.com", False, "番茄阅读页静态资源"),
    ("v5-hl-ali-reading-video.fqnovelvod.com", True, "阅读页信息流广告视频（保持拦）"),
    # —— 2026-11-07：拼多多「多处异常」排查 ——
    # 海哥源把 pddpic.com / pddugc.com 当广告域整族拦。DNS 层后缀匹配吃掉全部子域，
    # allow.txt 里原有点名的 7 条子域白名单在单文件格式客户端里不生效。
    # 实测依据见 data/mod/whitelist.txt 对应分区块。
    ("img.pddpic.com", False, "拼多多图片 CDN（cdn.dnsv1.com）"),
    ("funimg.pddpic.com", False, "拼多多图片（CNAME 目标曾被单列拦截）"),
    ("liveplay.pddpic.com", False, "拼多多直播播放（txlivecdn）"),
    ("video4.pddpic.com", False, "拼多多视频分片"),
    ("video-snapshot.pddpic.com", False, "拼多多视频封面"),
    ("cfg-2.pddpic.com", False, "拼多多播放器配置下发"),
    ("img.pddugc.com", False, "拼多多评价晒图 / UGC（pddlego-dk 调度）"),
    ("opencdnpddpic2.cdn.vsjwtcdn.com", False, "拼多多图片备用接入域（与 funimg 同 IP）"),
    ("m.pinduoduo.net", False, "拼多多移动端网关（CNAME → gw-c-sht-isp.pinduoduo.com）"),
    ("myangkeduo.com", True, "仿冒 yangkeduo.com（保持拦）"),
    ("pinduoduo.cn", True, "域名停放平台 22.cn，非官方（保持拦）"),
    # —— 2026-11-07：关键功能域体检抓到的三起整域/整站误拦 ——
    ("bank.pingan.com", False, "平安银行（海哥源整域拦了 pingan.com，实测 200 正常银行页）"),
    ("www.10jqka.com.cn", False, "同花顺官网（被精确拦，实测 200 / Server: Stargate）"),
    ("gchat.qpic.cn", False, "微信群聊图片 CDN（腾讯 NWSs，拦了群图全裂）"),
    # —— 2026-11-07：APP 视频/开屏广告 SDK 补全（含 5 条白名单放行剔除）——
    ("cn-api.anythinktech.com", True, "TopOn/AnyThink 聚合 SDK 请求入口"),
    ("adx.anythinktech.com", True, "TopOn 广告交易接口"),
    ("tk.anythinktech.com", True, "TopOn 广告交易接口"),
    ("api.e.kuaishou.com", True, "快手联盟广告接口"),
    ("api2.e.kuaishou.com", True, "快手联盟广告接口（备用）"),
    ("open.e.kuaishou.com", True, "快手联盟（白名单曾整条放行，exclude.txt 第七节剔除）"),
    ("sdk.e.qq.com", True, "优量汇 SDK 入口（白名单曾放行）"),
    ("v.gdt.qq.com", True, "广点通曝光上报（白名单曾放行）"),
    ("pgdt.gtimg.cn", True, "广点通素材 CDN（白名单曾放行）"),
    ("adsmind.gdtimg.com", True, "广点通素材服务"),
    ("pgdt.ugdtimg.com", True, "广点通素材 CDN"),
    ("dc.sigmob.cn", True, "Sigmob 激励视频（白名单曾放行）"),
    ("t7z.cupid.iqiyi.com", True, "爱奇艺贴片广告调度子域"),
    ("ad.bilibili.com", True, "B 站广告位投放"),
    ("cm.bilibili.com", True, "B 站广告投放系统"),
    # 前面几条必须拦，下面这几条必须放——视频 App 的正片与图片命门
    ("api.bilibili.com", False, "B 站全站 API（拦了 App 全废）"),
    ("vv.video.qq.com", False, "腾讯视频播放地址接口（200 返回 JSON）"),
    ("t5.a.yximgs.com", False, "快手图床（拦了碎图）"),
    ("adss.video.qq.com", True, "腾讯视频贴片广告（本地 134 条腾讯广告域里的一条，须保持拦）"),
    # —— 2026-11-07：红果短剧 / 番茄小说 / 抖音 遗漏补全 v4 ——
    ("tnc11-bjlgy.zijieapi.com", True, "TNC 广告调度新集群（老规则只覆盖 tnc0/tnc3，广告照选）"),
    ("tnc11-alisc1.snssdk.com", True, "TNC 广告调度新集群（snssdk 变体）"),
    ("tnc3-alisc1.snssdk.com", True, "TNC 广告调度（snssdk 变体，此前只拦了 .zijieapi.com）"),
    ("p3-ad-sign.douyinpic.com", True, "抖音广告素材签名（此前只拦了 byteimg 侧）"),
    ("p3-ad-aweme.byteimg.com", True, "抖音广告图 CDN"),
    ("p3-ad.bytecdn.cn", True, "广告视频 CDN（p*-ad 前缀为广告专用）"),
    ("v6-daily-reading-ad.qznovelvod.com", True, "红果每日切广告视频（v6 分片此前漏拦）"),
    # 正片侧守卫：与上面广告域只差一个词，拦错就是白屏/裂图
    ("v11-reading-video.qznovelvod.com", False, "番茄正片视频（与 v11-reading-ad 一字之差）"),
    ("p3-novel-sign.byteimg.com", False, "番茄正片图签名（与 p3-ad-sign 一字之差）"),
    ("p3.douyinpic.com", False, "抖音正片图床（上游有源在拦，须保持放行）"),
    ("lf3-reading.fqnovelpic.com", False, "番茄阅读页图床"),
    ("gecko.zijieapi.com", False, "字节热更新资源包（拦了页面白屏）"),
    # —— 2026-12-09：钉钉极速打卡 / 抖音搜索评论 误拦修复 ——
    # 这几条是「整族被上游当广告拦、白名单只补了族根域名」的漏网，
    # 症状不是少看广告，而是打卡不触发、搜索页与评论区报网络错误。
    ("resolver.dingtalk.com", False, "钉钉网络探测（拦了客户端判网络异常，极速打卡不触发）"),
    ("gecko5.zijieapi.com", False, "抖音热更新配置下发（拦了搜索页拉不到配置）"),
    ("gecko3-lf.zijieapi.com", False, "抖音配置下发地域集群（-hl/-lf/-lq 同族）"),
    ("bsync5-normal-lq.zijieapi.com", False, "抖音客户端数据同步（拦了列表/评论不刷新）"),
    ("imapi5-oth-lq.zijieapi.com", False, "抖音评论/IM 接口（拦了评论区加载失败）"),
    ("minigame5-normal.zijieapi.com", False, "抖音小游戏运行时"),
    ("jsb.zijieapi.com", False, "字节 JSSDK 桥接（拦了站内 H5 按钮失效）"),
    ("ads5-normal-lq.zijieapi.com", True, "抖音广告计费（与功能族只差一个词，须保持拦）"),
]

def evaluate(cases, sets, suffix_files, exact_files, dead, nxdom_fn,
             drift_max=DRIFT_WARN_MAX):
    """纯判定：不读文件、不打印、不联网，单测可直接覆盖。

    返回 (rows, fails, skipped_dead, drift_warn)：
      rows 每条形如 {"dom","exp","res","status","how","note"}，
           status ∈ ok / fail / dead / drift；
      fails 熔断计数（含「漂移超过 drift_max」的追加惩罚）；
      skipped_dead / drift_warn 供末尾明细汇总。
    nxdom_fn 注入「域名是否已死」的现场探测，单测传 lambda 即可离线跑。
    """
    fails = 0
    rows = []
    skipped_dead = []
    drift_warn = []          # 期望拦但一致放、域名仍存活 → 上游规则漂移，警告不熔断
    for dom, exp, note in cases:
        if exp and in_dead(dom, dead):
            skipped_dead.append((dom, note, "dead.txt"))
            rows.append({"dom": dom, "exp": exp, "res": [], "status": "dead",
                         "how": "dead.txt", "note": note})
            continue
        suffix_res = []
        for f in suffix_files:
            h, _ = hit(sets[f], dom)
            suffix_res.append("拦" if h else "放")
        exact_res = []
        for f in exact_files:
            h, _ = hit(sets[f], dom)
            if h:
                exact_res.append("拦")
            elif exp:  # 期望拦但精确集里没有：看是不是父域在场 → 格式限制
                exact_res.append("放†")
            else:
                exact_res.append("放")
        res = suffix_res + exact_res
        consistent = len(set(suffix_res)) == 1
        good = consistent and (suffix_res[0] == "拦") == exp
        # 🩹 期望「放」时，精确格式（hosts）若拦了功能域同样是误杀，必须算失败。
        # 原实现只拿 suffix_res 定 good，把 exact_res 完全忽略——
        # 后缀格式放行、hosts 精确误拦的功能域会被判 ok 漏检（12-09 审查发现）。
        # 期望「拦」时不能这么处理：hosts 只精确匹配，父域在场时子域显示"放†"
        # 属格式限制，本就豁免，不能因它把一条正常拦截判成失败。
        if good and not exp and any(r == "拦" for r in exact_res):
            good = False
        if good:
            rows.append({"dom": dom, "exp": exp, "res": res, "status": "ok",
                         "how": "", "note": note})
            continue
        all_relaxed = all(r.startswith("放") for r in res)
        if exp and consistent and suffix_res[0] == "放" and all_relaxed:
            # 期望拦、8 种格式一致放行 —— 一致性本身没问题，只是这条规则没了。
            # 分两种：域名已死（计划内退役）vs 域名存活（上游删了拦截规则）。
            if nxdom_fn(dom):
                skipped_dead.append((dom, note, "现场双 DNS"))
                rows.append({"dom": dom, "exp": exp, "res": res, "status": "dead",
                             "how": "现场双 DNS", "note": note})
                continue
            # 域名仍存活：上游移除拦截属正常漂移，记警告不熔断（避免误报卡住日更）。
            # 但若一致放行是「格式不一致」造成的，上面 consistent 已排除，仍是失败。
            drift_warn.append((dom, note))
            rows.append({"dom": dom, "exp": exp, "res": res, "status": "drift",
                         "how": "", "note": note})
            continue
        fails += 1
        rows.append({"dom": dom, "exp": exp, "res": res, "status": "fail",
                     "how": "", "note": note})

    # 大面积漂移兜底：单个漂移是常态，成片消失就是事故（源站返半截 / 集体清理）。
    if len(drift_warn) > drift_max:
        fails += len(drift_warn) - drift_max
    return rows, fails, skipped_dead, drift_warn


def main():
    missing = [f for f in FILES if not (R / f).exists()]
    if missing:
        # 以前这里是 `if (R / f).exists()` 静默过滤：qx.list 被删掉、或 pipeline 少生成
        # 一种格式，本脚本照样「48 用例 0 失败」——因为那个格式根本不在比对集里。
        # 作为格式一致性闸门，产物不全本身就是失败。
        print(f"❌ 缺少产物：{', '.join(missing)}")
        print(f"   目录：{R}（先跑 python data/python/pipeline.py）")
        return 1

    sets = {f: parse(f) for f in FILES}
    bads = {f: s[2] for f, s in sets.items() if s[2]}

    print(f"解析格式：{', '.join(sets)}")
    for f, (e, sfx, _bad) in sets.items():
        print(f"   {f:<24s} {len(e) + len(sfx):>8,} 条")
    if bads:
        print("\n⚠️ 以下产物存在「既不是表头、也读不出域名」的行（writer 与 reader 可能已漂移）：")
        for f, n in bads.items():
            print(f"   {f:<24s} {n:>6,} 行无法解析")
    print()
    print(f"{'域名':36s} {'期望':5s} {'各格式结果':46s} 判定")
    print("-" * 110)

    rows, fails, skipped_dead, drift_warn = evaluate(
        CASES, sets, SUFFIX_FILES, EXACT_FILES, load_dead(), is_nxdom)

    for r in rows:
        dom, exp, res, note = r["dom"], r["exp"], r["res"], r["note"]
        if r["status"] == "dead":
            # dead.txt 里的用例不占表格行（与旧输出一致），只在末尾汇总
            if r["how"] != "dead.txt":
                print(f"{dom:36s} {'拦':5s} {'/'.join(res):46s} ☠ 域名已死，按计划跳过")
        elif r["status"] == "drift":
            print(f"{dom:36s} {'拦':5s} {'/'.join(res):46s} ⚠ 上游已移除拦截，警告")
        else:
            good = r["status"] == "ok"
            print(f"{dom:36s} {'拦' if exp else '放':5s} {'/'.join(res):46s} "
                  f"{'✓ ' + note if good else '✗ 不一致/不符 ' + note}")

    if len(drift_warn) > DRIFT_WARN_MAX:
        print(f"\n❌ 上游拦截规则漂移 {len(drift_warn)} 条，超过容忍上限 {DRIFT_WARN_MAX}，"
              f"疑似大面积规则丢失，按事故处理。")

    print("\n" + "=" * 110)
    print(f"产物 {len(FILES)} 个（后缀 {len(SUFFIX_FILES)} + 精确 {len(EXACT_FILES)}），"
          f"用例 {len(CASES)} 个，失败 {fails} 个，"
          f"死规则跳过 {len(skipped_dead)} 个，上游漂移警告 {len(drift_warn)} 个，"
          f"无法解析行 {sum(bads.values())} 行")
    if skipped_dead:
        print("☠️ 以下用例期望「拦」，但域名已判死，规则按计划清理：")
        for dom, note, how in skipped_dead:
            print(f"   {dom:36s} [{how}] {note}")
    if drift_warn:
        print("⚠️ 以下用例期望「拦」，8 种格式一致放行且域名存活——上游已移除拦截（警告，不熔断）：")
        for dom, note in drift_warn:
            print(f"   {dom:36s} {note}")
    print("† = hosts 为精确匹配格式，只覆盖上游明确列出的域名（未列出的子域拦不到）")
    if bads:
        print("❌ 有产物存在无法解析的行：reader 与产物语法已不一致，判定结果不可信")
    return 1 if fails or bads else 0


if __name__ == "__main__":
    sys.exit(main())
