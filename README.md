<div align="center">

<a id="top"></a>

# 天影规则聚合

29 路上游聚合、三层去重，生成 11 种客户端格式 + 2 条黑白合集（AdGuard 一条、DNS 一条），每天自动更新。订阅链接在下面，挑一个能对上你设备的复制走就行。

[![CI 状态](https://github.com/xiaolei7172/ADS/actions/workflows/Update-Rules.yml/badge.svg)](https://github.com/xiaolei7172/ADS/actions/workflows/Update-Rules.yml)
[![最近提交](https://img.shields.io/github/last-commit/xiaolei7172/ADS/master?label=%E6%9C%80%E8%BF%91%E6%9B%B4%E6%96%B0&color=success)](https://github.com/xiaolei7172/ADS/commits/master)
[![License](https://img.shields.io/badge/License-MIT-blue)](LICENSE)

[📥 订阅](#-订阅中心) · [🚀 快速开始](#-快速开始) · [⚠️ 必读](#-必读拦截规则要配白名单) · [📚 上游源](#-上游规则数据源) · [📜 更新历史](#-更新历史)

---

## 📊 项目统计

🕒 **更新时间**：2026-12-26 13:52:01（北京时间）

🚫 **广告拦截规则**：284703 条

🌐 **DNS 拦截域名**：256669 个

✅ **白名单放行规则**：7088 条

<!-- DL_STATUS_START -->
✅ **上游源状态**：29/29 全部下载成功
<!-- DL_STATUS_END -->

![规则量趋势](data/stats/trend.svg)

白名单不是每条都能在 DNS 层生效，这个心里有个数——`allow.txt` 共 7,088 条，纯域名 + 通配 3,799 条可直接生效，
   其余 3,289 条是路径级 / `$domain=` / 正则，只有浏览器版 AdGuard 认。

---

## 🚀 快速开始

每个订阅都给了两条链接：GitHub 原地址和国内加速地址，内容一模一样。人在国内就直接抄加速那条，快很多。哪天 `gh-proxy.com` 抽风连不上，把链接开头的 `https://gh-proxy.com/` 换成 `https://ghproxy.net/` 就行。

### 📥 订阅中心

| 规则 | 适用 | GitHub 直链 | 国内加速 |
| :--- | :--- | :--- | :--- |
| **黑白合集（一条搞定）** ⭐ | AdGuard 全家桶 | [combo.txt](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/combo.txt) | [combo.txt](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/combo.txt) |
| **DNS 黑白合集（一条搞定）** ⭐ | AdGuard Home / OpenWrt / mosdns | [dns-combo.txt](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/dns-combo.txt) | [dns-combo.txt](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/dns-combo.txt) |
| AdGuard 拦截 | AdGuard 全家桶 | [adblock.txt](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/adblock.txt) | [adblock.txt](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/adblock.txt) |
| AdGuard Home DNS | AdGuard Home / OpenWrt | [dns.txt](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/dns.txt) | [dns.txt](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/dns.txt) |
| 仅域名 | 通用 | [ad-domain.txt](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/ad-domain.txt) | [ad-domain.txt](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/ad-domain.txt) |
| Quantumult X | iOS / iPadOS | [qx.list](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/qx.list) | [qx.list](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/qx.list) |
| SmartDNS | SmartDNS | [smartdns.conf](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/smartdns.conf) | [smartdns.conf](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/smartdns.conf) |
| dnsmasq | OpenWrt / Pi-hole | [dnsmasq.conf](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/dnsmasq.conf) | [dnsmasq.conf](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/dnsmasq.conf) |
| hosts | 系统 / 路由器 | [hosts.txt](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/hosts.txt) | [hosts.txt](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/hosts.txt) |
| Mihomo / Clash | Clash / Mihomo / Stash | [mihomo.yaml](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/mihomo.yaml) | [mihomo.yaml](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/mihomo.yaml) |
| Surge | Surge / Loon | [surge.list](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/surge.list) | [surge.list](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/surge.list) |
| **白名单（必装）** | AdGuard / SmartDNS | [allow.txt](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/allow.txt) | [allow.txt](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/allow.txt) |
| SmartDNS 白名单 | SmartDNS | [smartdns-whitelist.conf](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/smartdns-whitelist.conf) | [smartdns-whitelist.conf](https://gh-proxy.com/https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/smartdns-whitelist.conf) |

### 客户端怎么配

| 客户端 | 要做的事 |
| :--- | :--- |
| AdGuard（Win / Mac / Android） | 内容拦截 → 添加自定义过滤器，订一条 `combo.txt` 就行（黑名单+白名单都在里面）；想分开订也可以 `adblock.txt` + `allow.txt` |
| AdGuard Home / OpenWrt / mosdns | DNS 拦截列表直接填一条 `dns-combo.txt` 就行（DNS 拦截 + 纯域名白名单都在里面）；想分得更清再填 `dns.txt` + 自定义放行 `allow.txt` |
| SmartDNS | 主配置加两行 `conf-file`，分别指向 `smartdns.conf` 和 `smartdns-whitelist.conf` |
| dnsmasq / hosts / QX / Surge / Mihomo | 只装单个拦截文件即可——构建时已按白名单剔除，无需另装 |

---

## ⚠️ 必读：拦截规则要配白名单

拦截和白名单最好一起订。只订拦截不订白名单，等于把误杀的风险全揽自己身上了。上游习惯按「公司主域」整族下发（`||pddpic.com^` 一条就带走全部子域），2026 年 11 月拼多多的图片和直播 CDN 就被这么误伤过一次。

- DNS 层全是**后缀匹配**，白名单就得写整域才管用：`@@||example.com^` 有效，写 `@@||img.example.com^` 会被父域规则直接吃掉。
- dnsmasq / hosts / QX / Surge / Mihomo 这些单文件格式，客户端不加载 `allow.txt`，构建时已经按白名单剔干净了，拿到手就是「白名单已生效」的版本。

**真遇到误杀**：先用 `grep -i 域名 data/rules/dns.txt` 查，命中行上面那行注释就写着来源；再判断一下，媒体 CDN、支付、政务、登录、地图这类一般是该放行的，广告、统计、埋点留着拦；然后 [提个 Issue](https://github.com/xiaolei7172/ADS/issues)，我在仓库侧整域放开，一次修好所有人——等不及的话就先在客户端自己加个整域例外。

### APP 视频广告能拦什么

DNS 只看域名，不看路径，所以能拦的是这些：开屏、激励、插屏广告走的是独立广告 SDK 域名（穿山甲、优量汇、快手联盟那些），基本都覆盖了。抖音、快手的信息流跟正片共用一个域，DNS 这层确实没法子。另外激励视频被拦之后，有些 App 会提示「无法领取奖励」，这是正常的，不是规则坏了。

---

## 🔄 发布策略（不提供历史回滚）

从 2026-12-09 起，这个仓库压平成了一个提交，**只有 master 上的最新规则**，不再打版本标签，也不留能回滚的旧包。订阅地址写死用 `master`：

```
https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/rules/dns.txt
```

碰上误拦，先在手机私人 DNS 的白名单里临时放行顶一下，再到本仓库的 `data/mod/whitelist.txt` 提交修复；等当天 CI 发布出去，本地那条临时放行就可以删了。

---

## 📚 上游规则数据源

29 路上游（23 拦截 + 6 白名单），另外还有 7 个本仓库自己的配置文件（自定义拦截、白名单、死域清单、精确剔除表、关键功能域、可信通配、拆父域表）。成品里每条规则都带了来源标注，发现误拦能直接查到是哪一路进来的。

<details>
<summary>展开查看全部来源</summary>

### 🔴 拦截规则（23 路）

| 来源 | 侧重 | 原始地址 |
| :--- | :--- | :--- |
| 1007-Hosts | Hosts 混合源 | [all](https://raw.githubusercontent.com/lingeringsound/10007_auto/master/all) |
| anti-AD 官方规则 | 命中率高、兼容性好 | [easylist.txt](https://anti-ad.net/easylist.txt) |
| AdRules DNS List | DNS 专用 | [dns.txt](https://gp.adrules.top/dns.txt) |
| AdGuard DNS Filter 官方 | DNS 专用（官方维护） | [filter.txt](https://adguardteam.github.io/AdGuardSDNSFilter/Filters/filter.txt) |
| OISD 拦截规则 | DNS 专用，低误杀 | [small.oisd.nl](https://small.oisd.nl/) |
| ~~OISD Big 拦截规则~~（已暂停） | DNS 专用，覆盖更广；2026-12-13 起暂停合并，与 small 高度重叠 | [big.oisd.nl](https://big.oisd.nl/) |
| URLhaus 恶意域名黑名单 | 恶意软件分发 / C2 | [filter_11.txt](https://adguardteam.github.io/HostlistsRegistry/assets/filter_11.txt) |
| ~~hagezi Multi Normal~~（已暂停） | 综合主力，覆盖面广但边缘拦截较多，2026-12-11 起暂停合并 | [multi.txt](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adblock/multi.txt) |
| hagezi 小米 / 华为 / OPPO / vivo / 字节 / 三星 / 苹果原生 | 各厂商设备遥测与开屏广告 | [dns-blocklists](https://github.com/hagezi/dns-blocklists/tree/main/adblock) |
| 个人合并规则 | 合并源 | [666/rules.txt](https://raw.githubusercontent.com/qq5460168/666/master/rules.txt) |
| 酷安@大萌主 | 接口 / SDK 广告 | [jiekouAD.txt](https://raw.githubusercontent.com/damengzhu/banad/main/jiekouAD.txt) |
| 浮风拦截规则 | 合并源 | [merged.txt](https://raw.githubusercontent.com/Thelongdarkorg/ad-rules-merged/main/merged.txt) |
| 海哥规则 | 国内 App 专项（腾讯 / 字节 / 小米 / 番茄系） | [HG/hg1.txt](https://github.com/2771936993/HG/blob/main/hg1.txt) |
| 茯苓拦截规则 | 国内综合拦截（日更） | [FuLingBlockList.txt](https://raw.githubusercontent.com/Kuroba-Sayuki/FuLing-AdRules/Develop/FuLingRules/FuLingBlockList.txt) |
| 秋风广告规则 | 综合拦截 | [AWAvenue-Ads-Rule](https://raw.githubusercontent.com/TG-Twilight/AWAvenue-Ads-Rule/main/AWAvenue-Ads-Rule.txt) |
| 乘风视频 / 通用规则 | 视频贴片 / 通用拦截 | [Adblock-Plus-Rule](https://github.com/xinggsf/Adblock-Plus-Rule) |
| 晴雅拦截规则 | 综合拦截 | [black.txt](https://raw.githubusercontent.com/rssvcn/qy-Ads-Rule/main/black.txt) |
| abclq Hosts 拦截规则 | Hosts 综合拦截 | [hosts.txt](https://raw.githubusercontent.com/abclq/home-dns-adblock/refs/heads/main/dist/hosts.txt) |
| 🏠 本仓库自定义 | 红果短剧 / 番茄小说专项等 | [adblock.txt](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/mod/adblock.txt) |

### 🟢 白名单规则（6 路 + 自定义）

| 来源 | 侧重 | 原始地址 |
| :--- | :--- | :--- |
| 当初白名单 | 综合放行 | [white.txt](https://raw.githubusercontent.com/qq5460168/dangchu/main/white.txt) |
| 李文杰白名单 | 中文站点放行 | [white.txt](https://raw.githubusercontent.com/liwenjie119/adg-rules/master/white.txt) |
| AdGuard 中文白名单 | 官方中文放行 | [allowlist.txt](https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/ChineseFilter/sections/allowlist.txt) |
| AdGuard 跟踪白名单 | 官方隐私放行 | [allowlist.txt](https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/allowlist.txt) |
| BlueSkyXN 白名单 | AdGuard Home 专用 | [ok.txt](https://raw.githubusercontent.com/BlueSkyXN/AdGuardHomeRules/master/ok.txt) |
| abclq 防误杀白名单 | 红果 / 抖音正片 CDN 防误杀 | [whitelist.txt](https://raw.githubusercontent.com/abclq/home-dns-adblock/refs/heads/main/config/whitelist.txt) |
| 🏠 本仓库自定义 | 误杀补救（优先级最高） | [whitelist.txt](https://raw.githubusercontent.com/xiaolei7172/ADS/master/data/mod/whitelist.txt) |

</details>

---

<!-- CHANGELOG:START -->
## 📜 更新历史（已归档）

2026-12-09 仓库压平成单提交后，历史版本和提交链接就都不保留了，之前那些功能变更记录也跟着历史一起清掉了。想知道现在是什么状态，看上面的统计和各产物文件就行。
<!-- CHANGELOG:END -->

---

## 🧪 拦截效果在线测试

<div align="center">

<a href="https://adblock-tester.com"><img src="https://img.shields.io/badge/AdBlock%20Tester-专业测试-blue?style=for-the-badge" alt="AdBlock Tester"/></a>
<a href="https://blockads.fivefilters.org/"><img src="https://img.shields.io/badge/Block%20Ads!-深度测试-green?style=for-the-badge" alt="Block Ads"/></a>
<a href="https://adblock.turtlecute.org/"><img src="https://img.shields.io/badge/Ad%20Blocker%20Test-全面测试-orange?style=for-the-badge" alt="Ad Blocker Test"/></a>

</div>

---

<div align="center">

**⭐ 有帮助欢迎点个 Star** · 🙏 致敬各上游规则作者

💬 遇到 **误拦 / 漏拦**？[提交 Issue](https://github.com/xiaolei7172/ADS/issues/new/choose) 反馈，误拦优先加白名单放行

📄 [MIT License](LICENSE) · 🔄 每日自动更新 · [⬆ 返回顶部](#top)

</div>
