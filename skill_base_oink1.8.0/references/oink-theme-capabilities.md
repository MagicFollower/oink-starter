# OINK 主题能力清单（OINK v1.8.0）

本文对应技能内置主题 `assets/theme/oink-main/oink-main/`，来源为上游 `github.com/pgsty/oink` tag `v1.8.0`。该目录会被拷成 `<site>/oink-main/`，由 `go.mod` 的本地 replace 消费。除特别标注外，结论来自源码与本轮真实构建；未做浏览器验证的项目集中列在文末。

## 1. v1.8.0 基线与变化

- 主题 1,311 文件 / 34,616,542 字节；Go 指令为 1.27.4。
- **纯 CSS**：主题样式在 `assets/css/td/`，由 `layouts/_partials/head-css.html` 加载。不需要 Hugo Extended、Sass、Node.js、npm 或 PostCSS。
- **不再声明最低 Hugo 版本**：`theme.toml` 没有 `min_version`；上游测试记录使用 Hugo 0.170+，本包实测 Hugo 0.170.1 标准版。不要把「不声明」改写成上游承诺的最低版本。
- **六套预设**：`paper, slate, github, ink, news, terminal`。`github` 与 `news` 是 v1.8 新增；`params.ui.preset_menu` 可设数组。默认必须包含 `params.ui.preset`。
- **新增媒体运行时** `assets/js/media.js`；社交引用使用 `> [!SOCIAL]`，旧 `social` shortcode 已移除。
- **禁止** `--panicOnWarning` / `HUGO_PANICONWARNING`。WARN 要保持可见并检查；不再存在旧版 LibSass 弃用警告作为可接受基线。
- **供应链校验**：`VENDOR.json` schema 1，以 SHA-256 覆盖 `assets/third_party` 与 `static/webfonts` 文件树及列出的依赖工件。`scaffold.py` 会验证文件数、树哈希与 artifact 哈希。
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

构建命令：

```bash
GOTOOLCHAIN=local GOPROXY=off hugo --cleanDestinationDir
```

`baseURL` 写根；部署子路径通过静态服务器目录实现。`relativeURLs` 与带子路径的 baseURL 叠加会产生双前缀资源 URL。完整功能走 HTTP；`file://` 下 production 资源的 `integrity` + `crossorigin` 会被 CORS 拦截。

## 3. Callout 与社交引用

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

v1.8 的 `SOCIAL` 用于社交帖子引用，例如：

```markdown
> [!SOCIAL]{avatar="images/avatar.png" date="2026-11-28" url="https://example.org/post" platform="Web"}
> 被引用的内容。
```

`social` shortcode 已移除，继续调用会报 shortcode 不存在。

## 4. 图表与媒体

### Mermaid

渲染链：

1. `layouts/_markup/render-codeblock-mermaid.html` 输出 figure、舞台、可读源码与 JSON 图源。
2. `layouts/_partials/scripts/mermaid.html` 输出按需加载配置。
3. `assets/js/mermaid.js` 向共享运行时登记渲染器；`assets/js/diagram.js` 在接近视口时唤醒（`IntersectionObserver`，`rootMargin: 320px`）。

因此页面截图前先把图滚到视口附近；源码态不是失败，也不是成功。`validate_mermaid.py` 直接调用内置 Mermaid 引擎做语法解析，不经过懒渲染，不能替代页面渲染验收。

### PlantUML

开关在 `params.plantuml.enable`（不在 `params.ui` 下）。启用后使用 vendored 的 PlantUML/Viz.js 本地渲染，不需要 Java、Graphviz 或服务端。`validate_mermaid.py` 不覆盖 PlantUML 语法；full 模式的图表门槛仍要求至少一个 Mermaid 围栏。

### 其他数据围栏

`layouts/_markup/` 提供 `mermaid, markmap, plantuml, echarts, infographic, math, chem, filetree, gallery, checksums` 等渲染。markmap、PlantUML、Draw.io 等能力有各自开关，使用前核对主题 `hugo.yaml` 和对应 runtime；不要因为围栏存在就假定所有外部服务均可离线使用。

## 5. 作者侧排版标记

| 写法 | 用途 | 注意 |
|------|------|------|
| 表格后紧贴 `{#id .wide}` | 技术宽表 | 放表格上方会静默不生效；id 必须 ASCII |
| 表格后紧贴 `{#id .expand}` | 独立阅读抽屉 | 与 `.fields` 互斥 |
| ```` ```bash {.td-code-command} ```` | 单行命令条 | 多行、行号或折叠会告警并退回普通代码块 |
| `{{< cards variant="list" >}}` | 分隔线卡片列表 | 非法 variant 退回网格 |
| `{{< steps variant="compact" >}}` | 紧凑步骤 | 没有 `step` 子 shortcode，条目是三级标题 |
| Markdown 列表末尾 `{.cards}` / `{.steps}` | CSS 网格与步骤条 | 依赖 Goldmark block attributes |
| `filetree` 的 `wrap=true` | 长注释换行 | 默认 false |

表格示例：

```markdown
| 项 | 值 |
|---|---|
| timeout | 30s |

{#timeout-table .wide caption="超时参数（示例）"}
```

产物应包含 `<table id="timeout-table" class="wide td-table--wide">`。`.expand` 还会产生 `td-table-frame`；页内共享一个 `data-td-table-reader`。中文 id 会被丢弃并 WARN，题注可以保留中文。

## 6. 内容外壳、导航与首页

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

## 7. 搜索、输出与预设

- 离线搜索由 `params.offline_search` 开启；索引文件为 `offline-search-index.<lang>.<hash>.json`，运行时走本地 Lunr，不访问 CDN。
- 模板启用 home 的 HTML/RSS/markdown/LLMS、page 的 HTML/markdown、section 的 HTML/RSS/print/markdown。检查 `llms.txt`、`_print/`、各页 `index.md` 是否生成。
- LLMSFULL、NAVJSON、BookManifest 有模板但本技能默认不启用。
- Appearance 读取 `params.ui.preset_menu`。六套全开时产物应出现六个预设名；切换写入 `localStorage['td-preset']`，换回站点默认时删除该键。

## 8. 本包实测与验证边界

2026-11-29，Hugo 0.170.1 标准版 + Go 1.27.4，隔离站点：

```text
Pages=51 Static files=34 ERROR=0 rc=0
scaffold theme_files=1311 placeholders=0 preset=paper run_cmd=ok
verify --mode skeleton: FAIL=0 MANUAL=2 PASS=7 SKIP=1
```

已由脚本自证覆盖：缺 v1.8 标记、VENDOR artifact 损坏、错误发布记录、min_version 回归、缺 run.cmd、缺预设、缺导航、坏计划、坏审计夹具。换机必须重跑，不把以上数字当跨机器保证。

未完成浏览器验收：六预设逐页观感、Expo/gallery 手势与滑块、390px 实际铺格、PlantUML 真渲染、打印图表观感。机制存在不等于交互已验证。
