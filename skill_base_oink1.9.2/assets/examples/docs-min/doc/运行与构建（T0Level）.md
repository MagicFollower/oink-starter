# 运行与构建（T0Level）

读者设定：从没碰过这个工程的人。下面每条命令都跑过；换机器请按同样命令重跑，把数字换成自己的，不要把本文读数当跨机器验收依据。

环境口径：OINK v1.9.2 使用纯 CSS，不要求 Hugo Extended、Sass、Node.js 或 npm。本包两处 `go.mod` 都要求 Go 1.27.4；1.9.2 修复了 Hugo 0.173 兼容（上游 CHANGELOG），主题仍不声明最低 Hugo 版本。

> 读数说明：2026-12-29 在本包（OINK v1.9.2，Python 3.15.3，Hugo 0.173.2 标准版，Go 1.27.5）上重跑了主题校验、计划生成、内容审计、module 模式 Hugo 构建、产物层检查与 Mermaid 离线真解析，读数已更新；HTTP 服务与浏览器交互走查仍未验证。

## 一、前置要求

| 工具 | 要求 | 说明 |
|------|------|------|
| Hugo | 上游 1.9.2 修复 Hugo 0.173 兼容；主题不声明最低版本 | 主题是纯 CSS，标准版即可；2026-12-29 用 Hugo 0.173.2 标准版实测构建通过 |
| Go | ≥ 1.27.4 | 是**实际被执行**的那个 `go.exe`；低于下界时 Go 会试图拉工具链，离线机必然失败 |

```bash
hugo version
go version
```

环境变量：`GOTOOLCHAIN=local`、`GOPROXY=off`。两种失败形状：`binary with name "go" not found in PATH` 是没装；`go.mod requires go >= 1.27.4 (running go X)` 是实际执行的 Go 太低。设 `GOTOOLCHAIN=local` 只改报错形态，不会让旧 Go 够用。

## 二、从示例包生成站点

```bash
python <技能目录>/scripts/scaffold.py --out <站点目录>
python <技能目录>/scripts/use_example.py --example docs-min --site <站点目录>
```

`use_example.py` 会复制 `site.plan.json` 与正文、执行 `plan_site.py`，并打印下一条命令。它拒绝覆盖已有正文，除非加 `--force`。

2026-12-28 本机 1.9.2 读数：主题 1,500 文件（功能文件按字节复制，仅维护者文档 `AGENTS.md` 清理包外引用）；`plan_write: generated=9 articles_stubbed=0 articles_kept=2 placeholders_remaining=0`。

## 三、构建

```bash
PATH="<go 的 bin 目录>:$PATH" GOTOOLCHAIN=local GOPROXY=off hugo --cleanDestinationDir
```

2026-12-29 本机 1.9.2 实测（Hugo 0.173.2 标准版 + Go 1.27.5，module replace 模式）：

```text
 Pages            │ 35
 Static files     │ 34
Total in 1170 ms
```

判据：0 个 ERROR，rc=0。OINK 1.9.2 纯 CSS 构建不应再出现旧版的 `css.Sass: libsass was deprecated`；如果出现，先检查主题是否被旧版替换。主题契约禁止 `--panicOnWarning` / `HUGO_PANICONWARNING`，不要加。

## 四、本地预览

```bash
run.cmd            # Windows：双击或命令行；NO_OPEN=1 NO_PAUSE=1 便于脚本验证
```

`run.cmd` 会设好 `GOTOOLCHAIN=local`/`GOPROXY=off`，按 `GO_BIN → GO_FALLBACK → where go` 取 Go、按 `HUGO_EXE → where hugo → HUGO_FALLBACK` 取 Hugo，未显式指定 `PORT` 时从 8768 起找空闲端口并打印 Note。

完整功能必须走 HTTP：`file://` 打开 `public/index.html` 时，production 产物的 `integrity` + `crossorigin` 会被按 CORS 拦截，只剩无样式文字。

## 五、内容审计

```bash
python <技能目录>/scripts/audit_content.py --site . --plan site.plan.json --mode full --min-lines 260
```

2026-12-28 本机 1.9.2 实测：`articles=2 expected=2 dirs=5 stubs=0 problems=0 mode=full genre_checks=11`。

两篇正文都过结构门槛：≥260 行、3 个「💡 新人小结」、≥1 张 Mermaid、≥2 组表格、≥1 个带语言代码块、有「要点总结」，首个真实 H2 用「为什么…」开头。

## 六、统一验收

```bash
python <技能目录>/scripts/verify_site.py --site . --plan site.plan.json --mode full \
    --hugo hugo --go-bin "<go1.27.4 的 bin 目录>"
```

2026-12-29 本机 1.9.2 实测（Hugo 0.173.2 + Go 1.27.5，带真实构建）：`FAIL=0 MANUAL=2 PASS=8 SKIP=0`。两项 MANUAL 是 Mermaid 真解析与内容来源核对，**不是通过**。

产物核对还包括：`theme_files=1500`、`Pages=35 Static files=34 ERROR=0 rc=0`、`data-td-preset=paper menu=list:6`、`links_checked=7 broken=0 unmapped=0 home_urls=5 assets(pages=16 checked=226)`；产物存在 `llms.txt`、`offline-search-index.zh.8af82f6b290ca87ca9da63474b62598a.json`、`_print/docs`。

## 七、Mermaid 真解析与产物核对

```bash
python <技能目录>/scripts/validate_mermaid.py --site . --selftest
python -m http.server 8899 --directory _mermaid-harness
msedge --headless=new --disable-gpu --virtual-time-budget=15000 --dump-dom http://127.0.0.1:8899/index.html
```

读页内 `<pre id="out">`。2026-12-28 本机 1.9.2 实测（Edge headless=new）：`TOTAL=3 REAL_FAIL=0 SELFTEST=1/2 SELFTEST_PASS`。`TOTAL` 按源文统计，含写在代码围栏里的示例块。

产物层核对三例（2026-12-29 1.9.2 实测）：`<table id="param-migration-live" class="wide td-table--wide">`、`<table id="error-codes-live" class="expand">`、`<table id="wide-plus-expand" class="wide expand td-table--wide">`；`.expand` 另带 `td-table-frame`，页内共享一个 `data-td-table-reader` 抽屉。

## 八、常见故障

| 现象 | 结论 |
|---|---|
| `hugo server` 报 `go.mod requires go >= 1.27.4` | 命中的 Go 低于下界；换实际执行的那个 go.exe，改站点 `go.mod` 没用（主题那条也参与取下界） |
| 页面 200 但样式全丢、logo 碎图标 | `baseURL` 带了子路径，与 `relativeURLs` 冲突；改回根重跑计划与构建；`file://` 也不能验收完整功能 |
| 表格标记写了没生效 | 属性行必须**写在表格之后紧贴**；id 必须是 ASCII，中文 id 会被丢并打 WARN |
| `{{< step >}}` 报 shortcode 不存在 | steps 没有子 shortcode，条目是一个三级标题算一步 |
| 构建出现 `css.Sass` | 混入了旧 SCSS 主题；恢复 v1.9.2 纯 CSS 副本 |
| 构建通过但相册页不出图 | `type: expo` 要写在相册页自己的 front matter 上 |
| 外观菜单不是六套 | 检查计划的 `presetMenu`；六套为 paper/slate/github/ink/news/terminal |
