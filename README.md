# WeekFit 官网 (weekfit.net)

纯静态站,无框架、无构建依赖(只需 Python 3 标准库)。与 App 工程完全独立。

## 目录

```
locales/     每种语言一个 JSON(内含 _meta: code/name/order)← 唯一需要维护的内容
templates/   页面模板(base + landing + legal + support)
assets/      样式 + 图片(截图为营销素材的缩小副本)
build.py     生成器:locales × templates → 静态页
index.html / privacy/ / terms/ / support/   ← 生成产物(英语,站点根)
vi/…                                        ← 生成产物(越南语)
```

## 加一种语言(设计约束:零代码改动)

1. 复制 `locales/en.json` → `locales/de.json`(以德语为例)
2. 翻译各字段;`_meta` 改成 `{"code":"de","name":"Deutsch","order":2}`
3. `python3 build.py`

hreflang、语言切换器、`/de/` 目录全部自动生成。缺失的 key 自动回落英文
(和 App 里 `Loc()` 的行为一致)。隐私政策/条款的正文若 App 内已有翻译,
可直接从 `Localizable.xcstrings` 复制(本站 en/vi 就是这么来的)。

## 改文案

改 `locales/*.json` → `python3 build.py`。不要直接改生成的 HTML(会被覆盖)。

法务文案(privacy_sections / terms_sections)与 App 内
`PrivacyDocumentView.swift` / `TermsDocumentView.swift` 保持同源;
两边要一起改。

## 部署(Vercel)

首次:

1. 把 `weekfit-site/` 推成一个 GitHub 仓库(或作为子目录仓库)
2. vercel.com → Add New Project → 导入该仓库
   - Framework Preset: **Other**;Build Command / Output 均留空(纯静态)
3. Project → Settings → Domains → 添加 `weekfit.net`(+ `www.weekfit.net` 重定向),
   按提示到域名注册商配 DNS(A 记录 76.76.21.21 或 CNAME cname.vercel-dns.com)

之后每次 `python3 build.py` 后 push 即自动发布。

## App Store Connect 里填的 URL

- Marketing URL: `https://weekfit.net/`
- Privacy Policy URL: `https://weekfit.net/privacy/`
- Support URL: `https://weekfit.net/support/`

## 已知待办

- 越南语营销框截图源图(weekfit-appstore-localized_1/越南语)存在字形缺失
  (豆腐块),站点 vi 暂用纯净浅色截图;重新生成营销框后可统一
- 隐私政策(站点与 App 内同源)尚未提及:轻量产品分析事件、Meta 无参数
  转化事件(weekfit_onboarding_completed 等 3 个)。提审前建议两处同步补充
