# 运行与构建（T0Level）

读者设定：从没碰过这个工程的人。三条硬规矩：**每条命令必须本机跑过并把真实输出原样贴进「实测输出」**；跑不了或没跑的显式写「未验证」+ 原因；不许出现想象中的命令与想象中的输出。环境数字（耗时/体积/版本）标清口径。

## 一、前置要求

| 工具 | 口径 | 本机路径 | 说明 |
|------|------|---------|------|
| Hugo | 上游 1.9.2 修复 Hugo 0.173 兼容；主题不声明最低版本 | 【待填】 | OINK v1.9.2 使用纯 CSS，标准版与 Extended 均可，不需要 Sass、Node.js 或 npm |
| Go | 本站 `go.mod` 写 1.27.4 | 【待填】 | Go 只用于 Hugo Modules 解析；实际执行的 Go 必须满足 go.mod，低于下界时离线机不能自动下载工具链 |

```
【待填：hugo version 与 go version 的真实输出】
```

环境变量：`GOTOOLCHAIN=local`、`GOPROXY=off`。`binary with name "go" not found in PATH` 表示没装 Go；`go.mod requires go >= 1.27.4 (running go X)` 表示版本低于下界。设 `GOTOOLCHAIN=local` 只阻止自动下载并让错误直接可见，不会让旧 Go 够用。主题契约禁止 `--panicOnWarning` 和 `HUGO_PANICONWARNING`，WARN 要保持可见并复核。

## 二、项目启动（首次构建）

### 双击启动（Windows）

项目根目录的 `run.cmd` 供双击使用。它切到脚本所在目录，设置 `GOTOOLCHAIN=local` 与 `GOPROXY=off`，按 `HUGO_EXE → PATH → HUGO_FALLBACK` 找 Hugo，按 `GO_BIN → GO_FALLBACK → PATH` 找 Go，然后从 `DEFAULT_PORT`（默认 8768）向上探测到 `PORT_MAX`（默认 8787），在 `127.0.0.1` 启动 server 并打开浏览器。Hugo 不需要 Extended。

实测输出【待填：Project / URL / Hugo 版本 / Go 版本 / Built in】。

端口被占用时脚本自动顺延并打印 Note；要固定端口，在同一个命令行窗口先 `set PORT=9000`。Hugo 不在 PATH 时设置 `HUGO_EXE`。脚本验证设 `NO_OPEN=1`、`NO_PAUSE=1`。只改顶部 PROJECT CONFIG 块，不改下面的逻辑。

### 命令行构建

```bash
export GOTOOLCHAIN=local GOPROXY=off
hugo --cleanDestinationDir
hugo server -D
```

实测输出：

```
【待填：Pages / Static files / Total 原文】
```

判据：0 个 ERROR；检查并解释全部 WARN，不用 `--panicOnWarning` 掩盖它们。纯 CSS 主题不应再出现 LibSass 弃用警告；若出现，先确认 `oink-main/oink-main/` 没有被旧版主题替换。

## 三、本地调试

`hugo server` 的启动、重建与停止方式【待填：实测输出】。路由探针（`curl` 逐个真实状态码）：首页、`/docs/`、任一文章页、任一图片、搜索索引、一个不存在的路径（应为 404）。

浏览器实测（写明内核）：顶栏有「文档」入口且能进 `/docs/`；Appearance 能在六套预设间切换；Mermaid 出图数量与 SVG 宽度、表格与 callout 计数、`scrollWidth > innerWidth` 是否为 false、离线搜索能否命中。图表接近视口才渲染，验收前先滚到图前。

## 四、静态产物与打开方式

```bash
hugo --cleanDestinationDir --gc --minify --environment production --printPathWarnings
python -m http.server 8766 --directory public
```

实测输出与产物文件数/字节数【待填】。`relativeURLs: true` 让深层页面的资源按相对路径解析；canonical、RSS、sitemap、llms.txt 中的绝对链接仍取 `baseURL`，上线前改成真实域名。

**完整浏览必须走 HTTP。** production 产物的 CSS/JS 带 `integrity` + `crossorigin`，`file://` 的 origin 为 `null`，可能被浏览器 CORS 拦截。双击 `public/index.html` 只适合快速看纯文字，不作为功能验收结论。

## 五、改站点标题与首页文案

| 要改什么 | 改哪里 | 生效位置 |
|----------|--------|----------|
| 站点名、预设、菜单 | `site.plan.json` 的 `site`，再跑 `plan_site.py` | 顶栏、标签页、页脚、Appearance |
| 首页大标题/导语/按钮 | `site.plan.json` 的 `home` | 首页 |
| 文档总览卡片 | `site.plan.json` 的分类与板块 | `/docs/` |
| 顶栏额外入口 | `site.plan.json` 的 `site.menu` | 各页顶栏 |
| 站点级样式 | `assets/css/project.css` | 独立 project 样式表；不改主题 |

`hugo.yaml`、`README.md`、`data/home/zh.yaml` 与索引页由计划生成，直接手改会在重跑时被覆盖。

## 六、改图标与配图

站点 logo、favicon、分类 FontAwesome 图标、`static/images/` 配图与 URL 编码规则【逐项写清路径与生效位置】。配图引用不存在时审计脚本报 `BROKEN_IMAGE`。

## 七、发布与分发

发布档命令见第四节。必须随产物分发的文件包括离线搜索索引、`llms.txt`、`_print/`、字体与图标。Mermaid 等运行时由主题按页输出，检查实际页面引用，不要只按主题目录体积推断。未做真实部署就写「未验证」+ 原因。

## 八、交付判据与未验证项

| 脚本 | 判据 | 本轮实测 |
|------|------|----------|
| `verify_site.py` | 全站统一验收（构建/结构/链接/预设/顶栏） | 【待填：真实输出行】 |
| `audit_content.py` | 结构、front matter、文体门槛 | 【待填：真实输出行】 |
| `check_links.py` | 以 `public/` 为判据解析站内链接 | 【待填】 |
| `validate_mermaid.py` | 主题自带 Mermaid 引擎真解析全部图块 | 【待填】 |

判据自证：`verify_site.py --selftest` 必须 `SELFTEST_PASS`；空骨架的审计必须报出成片问题，否则说明判据没咬住。

## 未验证项汇总

| 项 | 状态 | 原因 |
|----|------|------|
| 【待填：逐条列全】 | 未验证 | 【缺工具/缺权限/离线/无目标环境】 |
