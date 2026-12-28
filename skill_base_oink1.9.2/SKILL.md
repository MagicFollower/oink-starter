---
name: oink-doc-site
description: 从零搭建 Hugo + OINK v1.9.2 中文文档站的全流程（骨架 → 计划 → 内容 → 构建 → 验收）；当用户要求「新建/搭建文档站」「用 Hugo / OINK 做一个技术文档站」「从空目录起一个文档站」，或给出产品名与读者对象要求起站时使用。
when_to_use: 用户说要搭 OINK/Hugo 文档站、从 0 建站，或要把一批主题资料组织成可构建的中文文档站时。
argument-hint: <站点目录> [站点主题或一句话说明]
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# 从 0 搭 Hugo + OINK v1.9.2 文档站

## Overview

在空目录里搭出可离线构建、可挂任意子路径、导航与首页完整的中文文档站，并用同一套判据完成骨架与成品验收。主题、字体、图标、Mermaid 与 PlantUML 运行时全部内置，不联网、不装 Node.js/npm、不需要 Hugo Extended。

主题 OINK v1.9.2 来自 `github.com/pgsty/oink` 的 tag `v1.9.2`（commit `b2a387111d2bf8b5f3a4d42c37cad6adf827d335`），内置 1,500 个文件 / 35,631,488 字节（仅清理了主题维护者文档 `AGENTS.md` 中指向包外目录的引用，功能文件未改）。1.9.x 增加顶部提示条、原生版本/角色空间、Duo View、仓库链接与分享二维码等站点级能力；本技能仍只生成单语言 `docs` 树。站点身份、首页、导航树和文章桩由 `site.plan.json` 驱动；`run.cmd` 提供 Windows 离线启动。

**两条纪律：**

1. **判据先证明会红，再拿绿色当结论。** 先跑 `verify_site.py --selftest`，末行必须是 `SELFTEST_PASS`。真实站点的 `problems=0` 之前，必须看过一次注入缺陷被报出来。
2. **只读技能目录里的材料。** 写作规范、体裁样章、主题能力清单一律给技能内路径；站点副本是交付物，骨架阶段可能还不存在。

## 适用范围与锁定项

| 锁定项 | 现状 | 换了会怎样 |
|--------|------|------------|
| 主题 | OINK **v1.9.2**，本地 module replace，纯 CSS | 换主题则 `references/oink-theme-capabilities.md` 与模板作废；旧版缺 v1.9.2 独有标记、VENDOR 校验失败 |
| 正文语言 | 中文单语 | `audit_content.py` 的口径要改；计划校验拒绝非 `zh` |
| 内容模式 | `skeleton`（只搭骨架）与 `full`（正文写完） | 两挡判据不同，不能混绿 |
| 取源 | 用户材料、官方文档或真实命令输出 | 整站复刻既有文档站应使用专门的复刻流程 |
| 构建 | 站点/主题 `go.mod` 均为 Go 1.27.4；1.9.2 修复 Hugo 0.173 兼容，主题不声明最低版本 | 旧 Go 会试图下载工具链；主题没有 SCSS，标准版 Hugo 即可；2026-12-29 已用 Hugo 0.173.2 标准版 + Go 1.27.5 实测 module 构建通过，浏览器走查仍需按 Step 5 执行 |

不适用：多语言站、需要登录/内网取源、只写一两篇文档（直接照 `assets/example-docs/` 的体裁写即可）。

## Step 0 先明确站点口径

| 口径 | 必须明确 | 影响 |
|------|----------|------|
| 站点主题与读者 | 产品名、定位、读者画像、已有材料/官方文档 | 决定分类与文章清单；无来源时只能写概念与结构，不能编默认值 |
| 内容模式 | `skeleton` 或 `full` | 决定是否写正文及最终验收模式 |
| 视觉预设 | 默认六套全开；也可单套或用户点名 | 只改 `preset` / `presetMenu`，不影响正文与判据 |
| 其他内容区 | docs、book、blog、swagger、expo | 每个内容区都必须在 `site.menu` 配顶栏入口 |
| 1.9.x 可选能力 | 顶部提示条/版本/角色/对照/仓库链接/二维码默认不写入计划 | 需要时按 `references/oink-theme-capabilities.md` 第 7 节单独配置并重新验收 |

六套预设顺序为 `paper, slate, github, ink, news, terminal`。无回答时采用六套全开，不是主题默认的单预设。`preset` 必须在 `presetMenu` 列表里。

同时确认输出目录与工具链：

```bash
hugo version   # 不要求 extended；1.9.2 修复 Hugo 0.173 兼容（上游），以本机输出为准
go version     # 本包两处 go.mod 均要求 1.27.4
```

Hugo 不在 PATH 时用 `--hugo <exe>`，`run.cmd` 用 `HUGO_EXE` 指向同一个 exe；Hugo 调不到 Go 时用 `--go-bin <go 的 bin 目录>`。缺工具就报告缺什么并停下，不要现场换工具链。

**两条硬口径：**

- **`baseURL` 一律写根**（如 `https://docs.example.com/`）。挂子路径靠部署目录，不要把子路径写进 `baseURL`：与 `relativeURLs: true` 叠加会产生双前缀资源 URL，页面 200 但样式全丢。
- **站点级自定义开关写进 `site.plan.json` 的 `site.params`**。`plan_site.py` 每次重写 `hugo.yaml`，手改的键会消失；`site.params` 支持嵌套 dict，会渲染进 `params` 段。

Go 的两种失败：`binary with name "go" not found in PATH` 是没装；`go.mod requires go >= 1.27.4 (running go X)` 是实际执行的 Go 太低。`GOTOOLCHAIN=local` 只改报错形态，不会让旧 Go 够用；验收时显式给 `--go-bin` 并打印 `go version`。

**1.9.x 新增开关的口径：** `params.ui.announcement` / `language_suggest` / `version_banner` 自 1.9.1 起默认关闭；单语站无需开启。`plan_site.py` 把 `site.params` 追加为 `params:` 下的同级键，适合 `plantuml`、`repo`、`versions` 这类顶层键；模板已有 `params.ui:`，不要在 `site.params` 里再写 `ui:`（会生成重复键，可能覆盖 `preset` / `preset_menu`）。

**本包验证边界：** 2026-12-29 在本包上用 Hugo 0.173.2 标准版 + Go 1.27.5 + Python 3.15.3 重跑实测：全部 Python `--selftest` 与主题/VENDOR 校验通过；minimal docs-min 站点 module replace 构建成功（`Pages=35 Static files=34 ERROR=0 rc=0`），统一验收全量 `FAIL=0 MANUAL=2 PASS=8 SKIP=0`，产物层 preset/nav/links/llms/search/_print 均核对；gallery-min 骨架站构建 `Pages=82 Static files=34`、验收 `FAIL=0 MANUAL=2 PASS=7 SKIP=1`；Mermaid 离线真解析 `TOTAL=3 REAL_FAIL=0 SELFTEST=1/2 SELFTEST_PASS`。仍未验证：HTTP 服务与浏览器交互走查（页面图表懒渲染、PlantUML 出图、六预设观感、390px 窄屏与打印档呈现），交付前按 Step 5 补测。

## Step 1 落骨架

```bash
python <技能目录>/scripts/scaffold.py --out <站点目录>
```

期望 `theme ... files=1500`、`scaffold ... copied`、`plan ... copied=1`。主题必须含 v1.9.2 独有标记（`assets/css/td/ribbons.css`、`assets/js/announcement.js`、`assets/js/language-suggest.js`、`assets/js/compare-targets.js`、`layouts/_partials/hugo/project-mounts.html`）与一致的 `VENDOR.json`；`theme.toml` 不应出现 `min_version`，因为 1.9.2 仍不声明最低 Hugo 版本。缺件就重拷，不要注释掉校验器。

再烘焙主题必须按字节拷贝，不要经过 EOL 转换。`scaffold.py` 会校验 `VENDOR.json` 的两棵 SHA-256 文件树与全部依赖工件。

**接管既有站点**：不要重跑 scaffold 覆盖已有内容。按 `assets/scaffold/` 逐件补 `run.cmd`、`doc/运行与构建（T0Level）.md`、`.gitignore` 等，再进 Step 2/3；`verify_site.py` 的 scaffold 行会检查 run.cmd 契约。

## Step 2 写站点计划并生成

读 `references/site-plan.md`，把 `site.plan.json` 改成真实导航。最小结构：

```json
{
  "site": {
    "title": "产品文档",
    "description": "面向研发与运维的中文文档站，覆盖概念、上手与生产实践。",
    "baseURL": "https://docs.example.com/",
    "preset": "paper",
    "presetMenu": ["paper", "slate", "github", "ink", "news", "terminal"]
  },
  "categories": [
    {
      "dir": "01-overview",
      "title": "概览",
      "weight": 1,
      "desc": "先回答它是什么、为什么需要它、由哪些部分组成。",
      "sections": [
        {
          "dir": "认识系统",
          "title": "认识系统",
          "weight": 1,
          "desc": "从痛点与设计目标出发，建立整体心智模型。",
          "articles": [
            {
              "file": "what-is-it.md",
              "title": "它是什么，为什么需要它",
              "weight": 1,
              "desc": "从真实痛点出发，说明系统解决的问题、核心抽象与适用边界。",
              "sources": ["用户提供的项目简介"]
            }
          ]
        }
      ]
    }
  ]
}
```

设计口径：3–6 个一级分类，按读者认知顺序排；每分类 2–5 个板块，每板块 2–6 篇；一篇只归一个板块；description ≥ 20 字，写「解决什么问题」。

最小示例包：

```bash
python <技能目录>/scripts/scaffold.py --out <站点目录>
python <技能目录>/scripts/use_example.py --example docs-min --site <站点目录>
# 或 --example gallery-min
```

`docs-min` 是两篇成品文档；`gallery-min` 是 gallery 索引 + Expo 相册。两包都只有计划与正文，图片由脚本现场生成。

```bash
python <技能目录>/scripts/plan_site.py --plan <站点目录>/site.plan.json --check-only
python <技能目录>/scripts/plan_site.py --site <站点目录> --plan <站点目录>/site.plan.json
```

期望先 `PLAN_OK`，再 `problems=0` / `placeholders_remaining=0`。生成器重写 `hugo.yaml`、README、总览与分类/板块 `_index.md`、`data/home/zh.yaml`；已存在文章默认保留（`articles_kept`）。

文章 URL 是 `docs/<分类>/<板块>/<文章>/`；首页按钮/CTA 漏板块层会被 `BAD_HOME_URL` 拦住。计划只描述 docs 树，其他内容区需另建 `content/<section>/` 并加 `site.menu`：

```json
"site": { "...": "...", "menu": [
  { "name": "图集", "url": "/blog/", "weight": 2 },
  { "name": "相册", "url": "/albums/", "weight": 3 }
] }
```

`verify_site.py` 的 nav 判据逐个核对一级 section 的顶栏入口。确实不挂顶栏的目录写进 `site.menuSkip`；漏入口会 FAIL 并点名。

## Step 3 骨架验收

```bash
cd <站点目录>
GOTOOLCHAIN=local GOPROXY=off hugo --cleanDestinationDir
python <技能目录>/scripts/verify_site.py --site . --plan site.plan.json \
    --mode skeleton --hugo hugo [--go-bin <go的bin目录>]
```

期望 0 个 ERROR；OINK 1.9.2 纯 CSS 构建不应再出现 LibSass WARN。主题契约禁止 `--panicOnWarning` / `HUGO_PANICONWARNING`，不要加。

期望 `FAIL=0`，plan/scaffold/build/preset/nav/audit/links 全 PASS；`mermaid` 与 `source_ledger` 是 MANUAL，`delivery_doc` 在 skeleton 模式 SKIP。**MANUAL 不是通过。**

产物抽查：

- `public/index.html` 带 `data-td-preset="paper"`（或计划里的 preset），Appearance 菜单含六个预设；
- `public/llms.txt`、`public/offline-search-index.zh.<hash>.json`、`public/_print/` 存在；
- `check_links` 对 `<link>`/`<script>`/`<img>` 的 `broken=0`；
- 顶栏有「文档」入口，其他一级 section 也有入口；
- `NO_OPEN=1 NO_PAUSE=1 cmd /c run.cmd` 实跑成功，打印的 URL 返回 200；
- HTTP 下检查首页/文档/文章页、Appearance、离线搜索与 390px 窄屏。

`file://` 只适合看纯文字；production 产物的 `integrity` + `crossorigin` 会被 CORS 拦截。完整功能一律走 HTTP。

Windows 双击 `run.cmd` 会设置离线环境、按 `HUGO_EXE → where hugo → HUGO_FALLBACK` 与 `GO_BIN → GO_FALLBACK → where go` 找工具，从 8768 起选空闲端口。只改顶部 PROJECT CONFIG 块，不改逻辑。

骨架模式可以预览，但**不要说「内容已完成」**——文章桩还在。

## Step 4 写正文（仅 full 模式）

先读 `references/writing-spec.md`，按分类分批，一批 4–8 篇。每批给作者五样：目标文件绝对路径、计划条目、技能内写作规范绝对路径、对应体裁样章、事实来源。

必读：

- `assets/scaffold/doc/技术文档编写规范.md`（472 行 / 22,004 字节，含 OINK 1.9.2 排版与配置增强一节）
- `assets/example-docs/00-骨架.md` + `01`~`04` 中对应体裁
- `references/pitfalls.md` 的事实来源与判据词泄漏条目

硬门槛：首个真实 H2 含「为什么」；≥260 行；≥3 个「💡 新人小结」；≥1 个 mermaid；≥2 组表格；≥1 个带语言代码块；有「要点总结」；description ≥20 字。每批跑：

```bash
python <技能目录>/scripts/audit_content.py --site <站点目录> --plan <站点目录>/site.plan.json \
    --mode full --min-lines 260
```

`problems=0` 才交下一批。默认值、版本号、限制数值、命令输出只信用户材料、官方文档或真实运行；查不到就写「上游未给出」。每批在 `doc/内容来源.md` 登记来源。新文章写完删除 `<!-- OINK-STUB: ... -->` 标记。

## Step 5 交付验收

1. 填 `doc/运行与构建（T0Level）.md`：贴真实输出；没跑的写「未验证」+ 原因，不留 `【` 占位。
2. 跑 Mermaid 真解析：

   ```bash
   python <技能目录>/scripts/validate_mermaid.py --site <站点目录> --selftest
   python -m http.server 8767 --directory <站点目录>/_mermaid-harness
   msedge --headless=new --virtual-time-budget=8000 \
     --dump-dom http://127.0.0.1:8767/index.html
   ```

   期望 `TOTAL=<真实块数> REAL_FAIL=0 SELFTEST=1/2 SELFTEST_PASS`。
3. 统一验收：

   ```bash
   python <技能目录>/scripts/verify_site.py --site <站点目录> --plan <站点目录>/site.plan.json \
       --mode full --hugo hugo [--go-bin <go的bin目录>] --report <站点目录>/doc/验收汇总.md
   ```

   期望 `FAIL=0`；mermaid/source_ledger 仍是 MANUAL，delivery_doc 必须 PASS。
4. HTTP 下走首页 → 文档总览 → 文章 → 切预设 → 搜索 → 390px 无溢出。带图正文先把图滚进视口；懒渲染时源码态既不是失败也不是成功。
5. 核对 `.gitignore`：忽略 `public/`、`resources/`、`_mermaid-harness/` 等生成物；不要忽略 `oink-main/`、`content/`、配置与正文。
6. 确认 `run_cmd=ok` 并实跑一次；`baseURL` 写根，若部署到子路径就 curl 对应部署 URL。
7. 报告：站点路径、分类/板块/篇数、真实验收汇总、`SELFTEST_PASS`、run.cmd 输出、MANUAL 与未验证项。不要只写「搭好了」。

## 失败处理

| 现象 | 先查 | 处理 |
|------|------|------|
| `BAD_HOME_URL` | 首页按钮/CTA 是否漏板块层 | 改为 `docs/<分类>/<板块>/<文章>/`，或删自定义 home |
| `binary with name "go" not found in PATH` | 是否没有 go.exe | 装 Go 1.27.4，或用 `--go-bin` / `GO_BIN` 指定 |
| `go.mod requires go >= 1.27.4` | 实际执行的 Go 太低 | 换实际执行的 go.exe；只改站点 go.mod 不够，主题也参与取下界 |
| `VENDOR.json 校验失败` | 主题是否被换版、转换行尾或手工修改 | 按字节重拷 v1.9.2；不要绕过校验 |
| 构建出现 `css.Sass` 错误 | 是否混入旧主题 | 恢复 v1.9.2 纯 CSS 主题副本 |
| 顶部提示条/版本横幅没出现 | 1.9.1 起相关 `params.ui` 开关默认关闭 | 需要时按 `references/oink-theme-capabilities.md` 第 3 节显式开启 |
| `site.params.ui` 把 preset/菜单冲掉 | 模板已有 `ui:`，重复键覆盖 | `site.params` 只写顶层新键；`ui` 开关不要重复写入 |
| 顶栏空白 / 没有文档入口 | `menus.main` 是否被删 | 重跑 `plan_site.py`，补 docs 入口 |
| 内容区没有顶栏入口 | `site.menu` 是否漏条目 | 补条目并重跑计划；确实不挂的写 `menuSkip` |
| 页面 200 但样式全丢 | baseURL 是否带子路径、是否用了 file:// | baseURL 改根；改用 HTTP |
| 图只显示源码 | 图是否尚未接近视口 | 滚到图前再判；再用解析台验语法 |
| `{{< step >}}` 不存在 | steps 没有子 shortcode | 条目写成三级标题 |
| 相册构建通过但不出图 | 页级是否有 `type: expo` | 写在相册页自己的 front matter，不只写 section |
| 手改 `hugo.yaml` 被冲掉 | 是否用了 `site.params` | 把站点开关写进计划 |
| 外观只有单预设 | 计划是否写了六套 | 检查 `presetMenu` 与产物中的菜单 |
| `audit` 报 TOO_SHORT/FEW_NEWBIE/NO_MERMAID | 是否还是桩或梗概 | 按写作规范补正文；骨架用 skeleton 模式 |

## Resources

- `assets/examples/docs-min/`：最小文档站示例包（计划 + 两篇成品 + 来源清单 + T0Level）。
- `assets/examples/gallery-min/`：12 条目 gallery + 两个 Expo 相册，图片现场生成，模板零 PNG。
- `references/site-plan.md`：计划 schema、URL 规则与导航设计。
- `references/writing-spec.md`：规范条目与 21 类判据映射、分批写作。
- `references/oink-theme-capabilities.md`：v1.9.2 主题能力（含 1.9.x 顶部提示条、版本/角色、仓库链接等）、源码位置与验证边界。
- `references/pitfalls.md`：真实踩坑与处理。
- `scripts/scaffold.py`：落主题与模板；`--selftest` 自证。
- `scripts/plan_site.py`：计划校验与站点生成。
- `scripts/audit_content.py`：结构/文体审计。
- `scripts/check_links.py`：以 `public/` 为判据的链接与资源检查。
- `scripts/validate_mermaid.py`：生成离线 Mermaid 解析台。
- `scripts/use_example.py`：安装示例包，拒绝无 `--force` 覆盖正文。
- `scripts/verify_site.py`：统一验收入口。
- `assets/site.plan.example.json`：三分类示例计划。
- `assets/templates/hugo.yaml`：由生成器填值，不直接手改。
- `assets/scaffold/`：骨架文件；站点样式入口是 `assets/css/project.css`，旧 SCSS hooks 已退役。
- `assets/example-docs/`：六份体裁样章，只学结构不抄事实。
- `assets/theme/oink-main/oink-main/`：OINK v1.9.2 主题本体。
- `assets/fixtures/`：只被 `--selftest` 消费的夹具。

## 自证基线

2026-12-28 制作本技能包的环境（Python 3.15.3）：

```text
scaffold --selftest: theme_files=1500 src_files=1500 scaffold_ok=True rerun_kept=True
  gate_probe: 缺 v1.9.2 标记 FAIL、完整基线 PASS、vendor artifact 损坏 FAIL、min_version 回归 FAIL
  SELFTEST_PASS
plan_site / audit_content / check_links / validate_mermaid / use_example --selftest: SELFTEST_PASS
verify_site --selftest: 子脚本 PASS；错误发布记录、缺 v1.9.2 标记、缺 run.cmd、缺预设、缺导航、
  缺交付文档、坏计划、坏审计夹具等负向样本全部 FAIL，恢复后 PASS；SELFTEST_PASS
主题副本：1,500 文件 / 35,631,488 字节；VENDOR.json 树哈希与工件哈希校验通过
```

2026-12-29 真实工具链复测（Hugo 0.173.2 标准版 + Go 1.27.5，module replace 模式）：

```text
docs-min 全新 scaffold + use_example + verify --mode full（带真实构建）：
  FAIL=0 MANUAL=2 PASS=8 SKIP=0；Pages=35 Static files=34 ERROR=0 rc=0
  preset=paper menu=list:6；links_checked=7 broken=0 unmapped=0 home_urls=5
  audit: articles=2 expected=2 problems=0 mode=full genre_checks=11
  Mermaid 真解析（Edge headless=new）：TOTAL=3 REAL_FAIL=0 SELFTEST=1/2 SELFTEST_PASS
gallery-min 骨架站 verify --mode skeleton（带真实构建）：
  FAIL=0 MANUAL=2 PASS=7 SKIP=1；Pages=82 Static files=34 ERROR=0 rc=0
```

仍未验证：HTTP 服务与 run.cmd 实跑、浏览器侧页面图表懒渲染与 PlantUML 出图、六预设观感、
390px 窄屏与打印档呈现。换机必须按 Step 3/5 重跑并替换读数。

示例包复现：

```bash
python <技能目录>/scripts/scaffold.py --out <站点目录>
python <技能目录>/scripts/use_example.py --example docs-min --site <站点目录>
# 或 --example gallery-min
```

最终读数以换机重跑为准，不要把上面的数字当跨机器验收依据。

## 未确证项

- HTTP 服务、run.cmd 实跑与浏览器交互走查未在制作本包的环境重跑；换机后按 Step 3/5 复核。
- 1.9.x 新增的顶部提示条、原生版本、角色空间、Duo View、仓库链接、分享二维码只做了源码与配置核对，未在示例站启用或做浏览器验收。
- Expo、gallery 的浏览器交互与 390px 实际铺格未逐项验收。
- 六套预设只验证源码配置与菜单口径，未逐页人眼核对全部配色。
- LLMSFULL、NAVJSON、BookManifest 未启用。
- PlantUML 真渲染、打印档图表观感未做浏览器验收；Mermaid 仍由离线解析台单独验证。
- `file://` 完整功能不可用；完整浏览必须 HTTP。

## 收尾：`.gitignore`

站点根 `.gitignore` 是交付物；已有文件先读再补缺，不覆盖用户规则。至少忽略：

```gitignore
/public/
/resources/
/.hugo_build.lock
/.hugo_cache/
/.tmp/
/_mermaid-harness/
node_modules/
*.log
.DS_Store
Thumbs.db
desktop.ini
.idea/
.vscode/
*.swp
```

不要忽略 `oink-main/`、`content/`、`data/`、`static/`、必要的 `layouts/`、`hugo.yaml`、`go.mod`、`go.sum`、`site.plan.json`、`run.cmd`、`README.md`、`doc/`。

```bash
git check-ignore -v public resources _mermaid-harness .tmp oink-main content hugo.yaml site.plan.json run.cmd doc
```

输出应忽略生成物，不应忽略离线构建所需文件。不要为了检查而擅自 `git init`。
