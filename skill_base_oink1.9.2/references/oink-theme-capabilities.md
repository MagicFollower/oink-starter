# OINK 主题能力清单（OINK v1.9.2）

本文对应技能内置主题 `assets/theme/oink-main/oink-main/`，来源为上游 `github.com/pgsty/oink` tag `v1.9.2`（commit `b2a387111d2bf8b5f3a4d42c37cad6adf827d335`）。该目录会被拷成 `<site>/oink-main/`，由 `go.mod` 的本地 replace 消费。除特别标注外，结论来自源码阅读与包内校验；2026-12-29 已用 Hugo 0.173.2 标准版 + Go 1.27.5 完成 docs-min/gallery-min 端到端构建与产物层校验（见文末第 10 节），浏览器交互走查仍保留为未验证。

## 1. v1.9.2 基线与变化

- 主题 1,500 文件 / 35,631,488 字节；Go 指令为 1.27.4。为保持分发包离线自包含，仅清理了主题维护者文档 `AGENTS.md` 中指向包外同级目录的引用；主题样式、模板、脚本与 vendored 资产未改。
- **纯 CSS**：主题样式在 `assets/css/td/`，由 `layouts/_partials/head-css.html` 加载。不需要 Hugo Extended、Sass、Node.js、npm 或 PostCSS。
- **不声明最低 Hugo 版本**：`theme.toml` 没有 `min_version`。1.9.2 的 CHANGELOG 明确修复了 Hugo 0.173 兼容（仓库 actions、静态目录链接不再访问 Hugo 私有文件元数据），并保留 Hugo 0.172.1 的路径与挂载处理；不要把「不声明」改写成上游承诺的最低版本。
- **六套预设**：`paper, slate, github, ink, news, terminal`。`params.ui.preset_menu` 可设 `false` / `true` / 预设名数组，列表必须包含 `params.ui.preset`。
- **1.9.x 新增**：原生版本（`params.versions`）、角色空间（Hugo roles + `params.ui.roles.<role>`）、Duo View 对照（`params.ui.compare`）、顶部提示条（`announcement` / `language_suggest` / `version_banner`）、仓库链接（`params.repo`）、分享栏二维码（`params.ui.share` 加 `qr`）、`hreflang="x-default"` 与 Schema.org JSON-LD、Landing 紧凑双段式卡片、并行本地搜索构建。详见第 7 节。
- **保留自 1.8.0**：`assets/js/media.js`；社交引用使用 `> [!SOCIAL]`，`social` shortcode 已移除且在 1.9.2 仍不存在。
- **禁止** `--panicOnWarning` / `HUGO_PANICONWARNING`。WARN 要保持可见并检查。
- **供应链校验**：`VENDOR.json` schema 1，以 SHA-256 覆盖 `assets/third_party`（131 文件）与 `static/webfonts`（33 文件）文件树及列出的依赖工件。本包 1.9.2 副本的 `VENDOR.json` 与上游 v1.9.2 tag 一致，树哈希与工件哈希校验通过。
- 站点自定义样式只写 `assets/css/project.css`（以及按路径排序的 `assets/css/project/*.css`）。旧 `assets/scss/_styles_project.scss` hooks 会被忽略并警告；不要修改内嵌主题。

## 2. 配置与构建约束

站点模板 `assets/templates/hugo.yaml` 已启用本地模块替换、`relativeURLs`、离线搜索、print/markdown/LLMS 输出及 Goldmark 块属性。必须保留：

```yaml
module:
  imports:
    - path: github.com/pgsty/oink
      replacement: ./oink-main/oink-main

markup:
  goldmark:
    renderer:
      unsafe: true
    parser:
      attribute:
        block: true
      wrapStandAloneImageWithinParagraph: false
  highlight:
    noClasses: false
```

Hugo 不合并主题模块的 Goldmark 设置，所以这些键必须由站点自己提供。站点级自定义开关写进计划的 `site.params`，不要手改生成后的 `hugo.yaml`。

**site.params 的边界（1.9.x 特别注意）**：`plan_site.py` 把 `site.params` 作为 `params:` 下的同级键追加到生成配置里。像 `plantuml`、`repo`、`versions` 这类模板里还没有的顶层键可以直接写；模板的 `params.ui:` 已存在，不要在 `site.params` 里再写 `ui:`，否则生成重复映射键（可能覆盖掉 `preset` / `preset_menu`）。需要页面/站点级 `ui` 开关时，改 `site.params` 的机制需要先扩展，或显式扩展模板后自行维护。

构建命令：

```bash
GOTOOLCHAIN=local GOPROXY=off hugo --cleanDestinationDir
```

`baseURL` 写根；部署子路径通过静态服务器目录实现。`relativeURLs` 与带子路径的 baseURL 叠加会产生双前缀资源 URL。完整功能走 HTTP；`file://` 下 production 资源的 `integrity` + `crossorigin` 会被 CORS 拦截。

## 3. 顶部提示条（1.9.1 起）

九种 `baseof*.html` 布局在导航栏上方统一放置 `.td-ribbons` / `.td-ribbon`（`assets/css/td/ribbons.css`），继承六套预设的表面/描边/强调色，在 Zen 模式与 Duo View 分栏中隐藏，不进入 Print、Markdown、LLMS 与 RSS 输出。

| 开关（`params.ui.*`） | 默认 | 取值 | 说明 |
|------|------|------|------|
| `announcement` | `false` | `false` / Markdown 字符串 / 对象 `{ text, id, dismissible, tone: neutral\|accent\|warning, icon }` | 顶部公告条；可本地化到 `languages.<lang>.params.ui.announcement`，页级或 cascade 的 `announcement` 可覆盖。关闭状态记在 `localStorage['td-announcement:<id>']`。不支持的标记会告警并按字面显示 |
| `language_suggest` | `false` | `false` / `home` / `true` | 多语言站向读者推荐已有译文；页级 `language_suggest` 可覆盖。单语站没有可选译文 |
| `version_banner` | `false` | `false` / `archived` / `all`（`true` 等价于 `all`） | 原生多版本文档的版本横幅；页级或 cascade 的 `version_banner` 可覆盖；旧 `params.archived_version: true` 仍兼容，页级 `version_banner: false` 可关掉 |

1.9.1 升级说明：这组开关的默认值是 `false`（1.9.0 时期语言建议/版本通知曾经默认开启）。本技能生成的单语站不依赖这些提示条；需要时按上表显式开启，并注意 `ui` 键不要通过 `site.params` 重复写入。

## 4. Callout 与社交引用

GitHub 风格 callout：

```markdown
> [!NOTE] 可选标题
> 正文。

> [!WARNING]- 折叠并默认收起
> 正文。

> [!TIP]{icon="fa-solid fa-rocket"} 自定义图标
> 正文。
```

类型白名单：`note, tip, important, warning, caution, success, danger, question, example, quote, details`。未知类型降级为普通 blockquote。消费文件是 `layouts/_markup/render-blockquote-alert.html` 与 `layouts/_partials/content/attributes.html`。

`SOCIAL` 用于社交帖子引用（1.8.0 引入，1.9.2 保留）：

```markdown
> [!SOCIAL]{avatar="images/avatar.png" date="2026-12-26" url="https://example.org/post" platform="Web"}
> 被引用的内容。
```

`social` shortcode 已移除，继续调用会报 shortcode 不存在。

## 5. 图表与媒体

### Mermaid

渲染链：

1. `layouts/_markup/render-codeblock-mermaid.html` 输出 figure、舞台、可读源码与 JSON 图源。
2. `layouts/_partials/scripts/mermaid.html` 输出按需加载配置。
3. `assets/js/mermaid.js` 向共享运行时登记渲染器；`assets/js/diagram.js` 在接近视口时唤醒（`IntersectionObserver`，`rootMargin: 320px`）。

因此页面截图前先把图滚到视口附近；源码态不是失败，也不是成功。`validate_mermaid.py` 直接调用内置 Mermaid 引擎做语法解析，不经过懒渲染，不能替代页面渲染验收。1.9.2 的 Mermaid/PlantUML 查看器带 Diagram / Source 两个视图，文章控件位于右上角（RTL 为左上角），悬停或键盘聚焦时显现。

### PlantUML

开关在 `params.plantuml.enable`（不在 `params.ui` 下）。启用后使用 vendored 的 PlantUML/Viz.js 本地渲染，不需要 Java、Graphviz 或服务端。`validate_mermaid.py` 不覆盖 PlantUML 语法；full 模式的图表门槛仍要求至少一个 Mermaid 围栏。

### 其他数据围栏

`layouts/_markup/` 提供 `mermaid, markmap, plantuml, echarts, infographic, math, chem, filetree, gallery, checksums` 等渲染。markmap、PlantUML、Draw.io 等能力有各自开关，使用前核对主题 `hugo.yaml` 和对应 runtime；不要因为围栏存在就假定所有外部服务均可离线使用。

## 6. 作者侧排版标记

| 写法 | 用途 | 注意 |
|------|------|------|
| 表格后紧贴 `{#id .wide}` | 技术宽表 | 放表格上方会静默不生效；id 必须 ASCII |
| 表格后紧贴 `{#id .expand}` | 独立阅读抽屉 | 与 `.fields` 互斥 |
| ```` ```bash {.td-code-command} ```` | 单行命令条 | 多行、行号或折叠会告警并退回普通代码块 |
| `{{< cards variant="list" >}}` | 分隔线卡片列表 | 非法 variant 退回网格 |
| `{{< steps variant="compact" >}}` | 紧凑步骤 | 没有 `step` 子 shortcode，条目是三级标题 |
| Markdown 列表末尾 `{.cards}` / `{.steps}` | CSS 网格与步骤条 | 依赖 Goldmark block attributes |
| `filetree` 的 `wrap=true` | 长注释换行 | 默认 false |
| Landing `capabilities` 的 `visual.type: code` | 高亮代码面板 | 接受 `code` + `lang`（或 `lines` 的逐行前缀色）；两者同时给或都不给会告警并省略视觉 |

表格示例：

```markdown
| 项 | 值 |
|---|---|
| timeout | 30s |

{#timeout-table .wide caption="超时参数（示例）"}
```

产物应包含 `<table id="timeout-table" class="wide td-table--wide">`。`.expand` 还会产生 `td-table-frame`；页内共享一个 `data-td-table-reader`。中文 id 会被丢弃并 WARN，题注可以保留中文。

## 7. 1.9.x 站点级能力（默认未在本技能里启用）

这些能力来自 1.9.0–1.9.2 的 CHANGELOG 与主题配置；本技能的 `plan_site.py` 只生成单语言 `docs` 树，不会写入下列配置：

| 能力 | 配置/入口 | 说明 |
|------|-----------|------|
| 原生版本 | `params.versions`（数组，条目含 `name` / `version` / `url` / `kind` / `roles`）+ Hugo 版本配置 | 版本化手册与译文一起构建；页级可标记 `version_status: archived`、`version_shared: true` |
| 角色空间（audience space） | Hugo roles + `params.ui.roles.<role>`（`label` / `icon` / `listed` / `index`） | 一个工程构建公开/内部等多套空间；顶栏 Space 切换器按 `role → language → version` 解析 |
| Duo View 对照 | `params.ui.compare: true` | `B` 对照译文、`V` 对照版本，同角色内发现对应页面 |
| 版本分享链接 | `params.ui.version_link: true` | 版本页出现 `copy_version_link`，页级 `version_link` 可覆盖；需先配置版本前缀路由 |
| 仓库链接与提交溯源 | `params.repo`（URL 或映射：`url` / `project_url` / `platform` / `branch` / `subdir` / `urls`） | 识别 GitHub、GitLab、Gitea、Forgejo（Codeberg）、Gitee、GitCode；旧 Docsy `github_*` 仍兼容 |
| 分享栏二维码 | `params.ui.share` 列表加 `qr` | 本地生成 permalink 二维码，不访问外部服务 |
| SEO 与结构化数据 | `layouts/_partials/seo-*.html`、`schema.html` | `noindex`、canonical 收敛、`hreflang="x-default"` 与 Schema.org JSON-LD `@graph` |
| Landing 卡片 | landing `cards` | 紧凑双段式（标题/副标题 + 描述）；带链接的卡片整卡可点，省略冗余底部按钮；无链接卡片不悬浮 |
| 并行本地搜索 | 默认构建路径 | 普通 HTML worker 预生成页面记录；大于 2 MiB 的索引拆出 page-text 资源 |

角色/版本/对照是 `docs`/`book` 等外壳的增量能力，不改变现有单语 `docs` 站的输出契约；启用前请按上游 CHANGELOG 的升级说明补齐配置。

## 8. 内容外壳、导航与首页

主题支持 `docs, book, blog, swagger, expo` 五种阅读外壳。顶栏只渲染 `.Site.Menus.main`，不会自动添加 docs；生成器写入「文档」入口，其他一级 section 必须在计划的 `site.menu` 添加条目。

分类 `_index.md` 使用：

```yaml
type: docs
sidebar_root_for: self
sidebar_root_link_self: true
cascade:
  type: docs
```

Expo 相册的 `type: expo` 必须写在**相册页自己**的 front matter；只写 section 时子页不会走相册模板，构建零告警但不出图。图库演示还使用 `blog_index: gallery`，支持 wall/cards/seamless 与尺寸滑块；页级 `blog_index_toggle` 可切换 list/cards/table/gallery。

首页数据在 `data/home/<lang>.yaml`，`sections` 决定渲染顺序；模板支持 hero/cards/cta 等 landing sections。首页文案与 `hugo.yaml` 的 title 是两个数据源，改一处要检查另一处。

## 9. 搜索、输出与预设

- 离线搜索由 `params.offline_search` 开启；索引文件为 `offline-search-index.<lang>.<hash>.json`，运行时走本地 Lunr，不访问 CDN。
- 模板启用 home 的 HTML/RSS/markdown/LLMS、page 的 HTML/markdown、section 的 HTML/RSS/print/markdown。检查 `llms.txt`、`_print/`、各页 `index.md` 是否生成。
- LLMSFULL、NAVJSON、BookManifest 有模板但本技能默认不启用。
- Appearance 读取 `params.ui.preset_menu`。六套全开时产物应出现六个预设名；切换写入 `localStorage['td-preset']`，换回站点默认时删除该键。

## 10. 本包实测与验证边界

2026-12-28 生成本包时的校验：主题 1,500 文件 / 35,631,488 字节（仅 `AGENTS.md` 维护者文档移除包外路径引用）；`scaffold.check_theme()` 通过（v1.9.2 独有标记、CHANGELOG 1.9.2 发布记录、无 `min_version`、VENDOR 树哈希与工件哈希一致）；全部 Python `--selftest` 通过（读数见 `SKILL.md` 自证基线）。

2026-12-29 真实工具链实测（Hugo 0.173.2 标准版 + Go 1.27.5，module replace 模式）：最小 docs-min 站点构建 `Pages 35 / Static files 34 / ERROR=0 / rc=0`（耗时 1170 ms），统一验收全量 `FAIL=0 MANUAL=2 PASS=8 SKIP=0`；产物 `data-td-preset="paper"`、六预设菜单、顶栏「文档」入口、`llms.txt`、`offline-search-index.zh.*.json`、`_print/docs` 均存在，`check_links` 为 `links_checked=7 broken=0 unmapped=0`；gallery-min 骨架站构建 `Pages 82 / Static files 34`、验收 skeleton `FAIL=0 MANUAL=2 PASS=7 SKIP=1`；Mermaid 离线真解析（Edge headless=new）`TOTAL=3 REAL_FAIL=0 SELFTEST=1/2 SELFTEST_PASS`。

未在本环境重跑：HTTP 服务走查、浏览器侧页面图表懒渲染与 PlantUML 出图、六预设观感、390px 窄屏与打印档呈现。1.8.0 时期的旧构建读数不代表 1.9.2，换机仍须按 SKILL Step 3/5 重跑并替换。

已由脚本自证覆盖的负向样本：缺 v1.9.2 标记、VENDOR artifact 损坏、错误 CHANGELOG 发布记录、`min_version` 回归、缺 run.cmd/契约标记、缺预设、缺导航、缺交付文档、坏计划、坏审计夹具（恢复后均 PASS）。
