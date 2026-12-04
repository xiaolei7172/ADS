<div align="center">

<a id="top"></a>

# 🛸 天影规则聚合 · TianYing Rules Hub

**⚡ 强力去广告 · 每日自动更新 · 全平台适配 ⚡**

> 29 路上游聚合 · 三层真实去重 · 一套规则覆盖 11 种格式

[![CI 状态](https://github.com/xiaolei7172/ADS/actions/workflows/Update-Rules.yml/badge.svg)](https://github.com/xiaolei7172/ADS/actions/workflows/Update-Rules.yml)
[![最近提交](https://img.shields.io/github/last-commit/xiaolei7172/ADS/master?label=%E6%9C%80%E8%BF%91%E6%9B%B4%E6%96%B0&color=success)](https://github.com/xiaolei7172/ADS/commits/master)
[![License](https://img.shields.io/badge/License-MIT-blue)](LICENSE)

[📥 订阅](#-订阅中心) · [🚀 快速开始](#-快速开始) · [⚠️ 必读](#-必读拦截规则要配白名单) · [📚 上游源](#-上游规则数据源) · [📜 更新历史](#-更新历史)

---

## 📊 项目统计

🕒 **更新时间**：2026-12-04 17:40:23（北京时间）

🚫 **广告拦截规则**：276430 条

🌐 **DNS 拦截域名**：249598 个

✅ **白名单放行规则**：6854 条

<!-- DL_STATUS_START -->
✅ **上游源状态**：29/29 全部下载成功
<!-- DL_STATUS_END -->

![规则量趋势](data/stats/trend.svg)

**白名单只有约一半在 DNS 层生效**：`allow.txt` 共 6,854 条，纯域名 + 通配 3,575 条可直接生效，
   其余 3,279 条是路径级 / `$domain=` / 正则，仅浏览器版 AdGuard 有效。

---

## 🚀 快速开始

订阅地址分「GitHub 直链」和「国内加速」两列，内容逐字节一致，国内推荐加速列。加速通道 `gh-proxy.com` 不可用时，把链接开头的 `https://gh-proxy.com/` 换成 `https://ghproxy.net/`。

### 📥 订阅中心

| 规则 | 适用 | GitHub 直链 | 国内加速 |
| :--- | :--- | :--- | :--- |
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
| AdGuard（Win / Mac / Android） | 内容拦截 → 添加自定义过滤器，同时订阅 `adblock.txt` + `allow.txt` |
| AdGuard Home | DNS 拦截列表填 `dns.txt`；自定义过滤规则 → 放行填 `allow.txt` |
| SmartDNS | 主配置加两行 `conf-file`，分别指向 `smartdns.conf` 和 `smartdns-whitelist.conf` |
| dnsmasq / hosts / QX / Surge / Mihomo | 只装单个拦截文件即可——构建时已按白名单剔除，无需另装 |

---

## ⚠️ 必读：拦截规则要配白名单

只订拦截、不订白名单，等于把误杀风险全部收下。上游按「公司主域」整族下发（`||pddpic.com^` 一条带走全部子域），2026-11 就出过拼多多图片 / 直播 CDN 被误拦的事故。

- DNS 层全是**后缀匹配**，所以白名单必须**整域**：`@@||example.com^` 有效，`@@||img.example.com^` 会被父域规则吃掉。
- 单文件格式（dnsmasq / hosts / QX / Surge / Mihomo）客户端不会加载 `allow.txt`，构建时已按白名单剔除，成品本身就是「白名单已生效」版。

**遇到误杀怎么办**：① `grep -i 域名 data/rules/dns.txt`，命中行上方注释就是来源；② 媒体 CDN / 支付 / 政务 / 登录 / 地图一般该放行，广告 / 统计 / 埋点保留；③ [提 Issue](https://github.com/xiaolei7172/ADS/issues) 由仓库侧整域放行（推荐，一次修好所有人），急用就客户端加整域例外。

### APP 视频广告能拦什么

DNS 层只看域名、不看路径：**开屏 / 激励 / 插屏**走独立广告 SDK 域（穿山甲、优量汇、快手联盟等），已覆盖；**抖音 / 快手信息流**与正片同域，DNS 层无解。激励视频被拦后部分 App 提示「无法领取奖励」是预期行为。

---

## 🏷️ 版本回滚

每天打标签 `vYYYY.MM.DD`（同日多次加 `-2`、`-3`）。raw 链接支持 tag，出问题把地址里的 `master` 换成历史 tag 即回滚：

```
https://raw.githubusercontent.com/xiaolei7172/ADS/v2026.11.07/data/rules/dns.txt
```

---

## 📚 上游规则数据源

29 路上游（23 拦截 + 6 白名单），另有 6 个本仓库配置文件（自定义规则 / 白名单 / 死域清单 / 精确剔除表等）。每条规则在成品中标注来源，误拦可直接定位。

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
| URLhaus 恶意域名黑名单 | 恶意软件分发 / C2 | [filter_11.txt](https://adguardteam.github.io/HostlistsRegistry/assets/filter_11.txt) |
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
## 📜 更新历史

> 仅收录**功能性变更**；CI 每日的例行规则更新（`✅ 规则自动更新` 提交）不列出。完整记录见 [Commits](https://github.com/xiaolei7172/ADS/commits/master)。

### 📅 2026-12-04

| 类型 | 变更内容 | 提交 |
| :--- | :--- | :--- |
| 🔧 修复 | 修复 9 项审查问题（4🔴+5🟠）：尾点规范化/分支Tag/Probe污染/Token安全等 | [`68e80b1`](https://github.com/xiaolei7172/ADS/commit/68e80b1) |
| 📖 文档 | 修正上游构成表述歧义（6 个为配置文件非规则源） | [`145ef8f`](https://github.com/xiaolei7172/ADS/commit/145ef8f) |
| 📖 文档 | README 精简改写：872→233 行，更新历史限 7 天防膨胀 | [`79b5bb2`](https://github.com/xiaolei7172/ADS/commit/79b5bb2) |

<details>
<summary><b>📅 2026-12-03</b> · 2 项变更</summary>

| 类型 | 变更内容 | 提交 |
| :--- | :--- | :--- |
| 🩹 修复 | 分级自愈：死域与父域架空自动处置，杜绝反复熔断 | [`890debb`](https://github.com/xiaolei7172/ADS/commit/890debb) |
| 🛡 其他 | 校验闸门：用例域已死时现场双 DNS 确认并跳过（修复连日熔断） | [`383beb5`](https://github.com/xiaolei7172/ADS/commit/383beb5) |

</details>

<details>
<summary><b>📅 2026-11-29</b> · 1 项变更</summary>

| 类型 | 变更内容 | 提交 |
| :--- | :--- | :--- |
| ☠ 清理 | 死规则清单更新 2026-11-29 20:05 | [`f2450d1`](https://github.com/xiaolei7172/ADS/commit/f2450d1) |

</details>

<details>
<summary><b>📅 2026-11-23</b> · 2 项变更</summary>

| 类型 | 变更内容 | 提交 |
| :--- | :--- | :--- |
| 🪓 其他 | 拆父域：pull.yximgs.com（快手拉流 CDN，质检熔断修复） | [`900729f`](https://github.com/xiaolei7172/ADS/commit/900729f) |
| 🧹 清理 | 清理 6 条已失效本地规则（质检熔断修复） | [`291a89c`](https://github.com/xiaolei7172/ADS/commit/291a89c) |

</details>

<details>
<summary><b>📅 2026-11-22</b> · 1 项变更</summary>

| 类型 | 变更内容 | 提交 |
| :--- | :--- | :--- |
| ☠ 清理 | 死规则清单更新 2026-11-22 19:35 | [`1b7facb`](https://github.com/xiaolei7172/ADS/commit/1b7facb) |

</details>

<details>
<summary><b>📅 2026-11-20</b> · 1 项变更</summary>

| 类型 | 变更内容 | 提交 |
| :--- | :--- | :--- |
| ➕ 新增源 | 新增上游源：URLhaus 恶意域名黑名单（filter_11） | [`4dfe31e`](https://github.com/xiaolei7172/ADS/commit/4dfe31e) |

</details>

<details>
<summary><b>📅 2026-11-16</b> · 1 项变更</summary>

| 类型 | 变更内容 | 提交 |
| :--- | :--- | :--- |
| 🧹 清理 | 清理 10 条已失效本地规则（质检熔断修复） | [`8d7aa07`](https://github.com/xiaolei7172/ADS/commit/8d7aa07) |

</details>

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
