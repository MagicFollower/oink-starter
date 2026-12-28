# 踩坑清单（OINK v1.9.2）

只列真实付过代价的项。每条给出「现象 → 先查 → 处理」。

## 1. 中文与 emoji 计数不要用 shell

Git Bash 码页、`grep -c` 的行数口径都会造成误判。计数用 Python：`PYTHONIOENCODING=utf-8`、UTF-8 读文件、`str.count()` / `re.findall()`。`audit_content.py` 已采用这一口径。

## 2. Bash cwd 会漂，`/tmp` 不是 Windows Python 的 `/tmp`

每次 Bash 调用后 cwd 可能回到工作区根。脚本、站点与临时目录尽量用绝对路径；脚本支持 `OINK_DOC_TMP`。仓库内临时构建产物必须放在已忽略目录，或直接放仓库外。

## 3. 判据词会污染正文

审计报告和写作规范含 `NO_MERMAID`、方框字符示例等。正文抄入这些词会触发 `SELF_CHECK_LEAK`；用中文描述问题，规范里的反例不要搬进正文（代码块内也扫）。

## 4. skeleton 与 full 不能混绿

skeleton 的 `problems=0` 只说明导航、front matter、图片与权重没坏（`genre_checks=0`）。成品必须 full 验收且不能有 `STUB_PAGE`。

## 5. 先证明判据会红

`verify_site.py --selftest` 会注入占位符、错误主题版本、损坏 VENDOR 工件、缺 run.cmd、缺预设、缺导航、坏计划等缺陷，逐条要求 FAIL。没有 `SELFTEST_PASS`，真实站点的绿色不可信。

## 6. Mermaid 必须过真解析器

数围栏不等于图能渲染：

```bash
python <技能目录>/scripts/validate_mermaid.py --site <站点> --selftest
python -m http.server 8767 --directory <站点>/_mermaid-harness
msedge --headless=new --virtual-time-budget=8000 \
  --dump-dom http://127.0.0.1:8767/index.html
```

在 `#out` 读 `TOTAL=<真实块数> REAL_FAIL=0 SELFTEST=1/2 SELFTEST_PASS`。读不到读数时 `REAL_FAIL=0` 不可信；增大预算或检查 HTTP 服务。

## 7. v1.9.2 的工具链不是旧版那套

- Hugo **不要求 Extended**，主题纯 CSS。1.9.2 修复了 Hugo 0.173 兼容（仓库 actions 与静态目录链接不再访问 Hugo 私有文件元数据）；主题仍不声明最低 Hugo 版本。2026-12-29 已用 Hugo 0.173.2 标准版 + Go 1.27.5 实测构建通过，实际版本仍以本机 `hugo version` 为准。
- 主题不声明最低 Hugo 版本，`theme.toml` 没有 `min_version`；不要凭旧模板补一个。
- 站点与主题 `go.mod` 都写 Go 1.27.4。被 replace 的主题也参与取下界，只降站点那一行没用。
- 本地构建使用 `GOTOOLCHAIN=local GOPROXY=off`。Go 太低时会报 `go.mod requires go >= 1.27.4 (running go X)`；设 local 只改报错，不会修好版本。
- 纯 CSS 主题不应产生 `css.Sass: libsass was deprecated`。若出现，先检查是否混入旧主题。
- 任何 build/checker/preview/CI 都不要开 `--panicOnWarning` / `HUGO_PANICONWARNING`；警告保持可见并逐条检查。
- Hugo 报 `binary with name "go" not found in PATH` 时用 `--go-bin <bin目录>`，不是内容错误。

## 8. 预设配置层绿不等于产物层绿

主题副本必须是 v1.9.2，包含 `assets/css/td/`、`preset-config.html`、`assets/js/media.js`、`assets/css/td/ribbons.css`、`assets/js/announcement.js` 与 `layouts/_partials/hugo/project-mounts.html`。旧主题 + 正确配置可能静默失效。

判据看 `public/index.html` 的 `<html data-td-preset="...">`，并检查 Appearance 菜单是否含六套：`paper, slate, github, ink, news, terminal`。`preset` 必须在 `presetMenu` 内。浏览器切换写入 `localStorage['td-preset']`，切回默认时删键。

## 9. relativeURLs 不等于 file:// 可用

production 的 CSS/JS 带 `integrity` + `crossorigin`，`file://` 的 origin 为 null，会被 CORS 拦截，只剩无样式文字，Mermaid 与搜索不可用。完整验收走 HTTP。

首页 `data/home/<lang>.yaml` 和总览卡片的 URL 不会自动补板块层：

```text
正确：docs/01-overview/认识系统/what-is-it/
错误：docs/01-overview/what-is-it/
```

`BAD_HOME_URL` 在写盘前拦截；最终资源与链接以 `check_links.py` 对 `public/` 的检查为准。`unmapped` 非零时先修 URL 规则。

## 10. 搜索首次打开需要建索引

MB 级索引首次打开要一两秒建库，期间输入可能落空。等「正在加载搜索索引」消失再输入，不要误判搜索坏了。

## 11. 截图宽度不是布局视口

Edge `--window-size=390,844` 实测 `window.innerWidth` 可能更大。先读 `innerWidth` 与 `document.documentElement.scrollWidth`；真 390px 用 CDP `Emulation.setDeviceMetricsOverride`。内置浏览器窗口不可见时 viewport 可能为 0×0。

## 12. 主题 partial 覆盖必须同名

Hugo 按模板名精确查找；带说明性后缀的 partial 永远不会被调用。本骨架不附带主题 partial 覆盖。

## 13. 主题注释不替代消费方代码

站点不写 `markup` 时 Hugo 不合并主题的 Goldmark 设置。改配置前读 render hook 与消费方。预设默认是单套，六套全开来自计划的显式配置。

## 14. 计数用 os.walk，不用 glob

`glob` 不匹配点开头的路径段，会静默少数。主题基线是 **1,500 文件 / 35,631,488 字节**（其中 `AGENTS.md` 维护者文档已移除包外同级目录引用）；`scaffold.py` 与 selftest 用 `os.walk` 计数。

## 15. 注释和代码块里的链接不是链接

`check_links.py` 会剥 HTML 注释、围栏代码与行内代码。不要修模板注释中的示例路径；正文真链接也不要藏进代码块。

## 16. 重跑计划默认保留正文

`plan_site.py` 重写配置、README、总览与分类/板块 `_index.md`，但保留已存在文章（`articles_kept`）。改标题/描述/weight 优先改 front matter；确认要覆盖时才用 `--force`。

## 17. T0Level 的占位是交付判据

full 模式检查 `doc/运行与构建（T0Level）.md` 存在、无 `【`、含 `hugo` 与 `verify_site.py`、至少六个 H2。没跑过的命令写「未验证」与原因，不编输出。

## 18. 计划与磁盘双向对账

`NOT_WRITTEN` 是计划有、磁盘没有；`UNLISTED` 是磁盘有、计划没有。新增/删除文章都同步计划并重跑生成器。手改 weight 会触发 `DUP_WEIGHT` / `WEIGHT_GAP`。

## 19. 事实来源先定再写

默认值、版本号、数值、异常类型来自用户材料、官方文档或真实运行。没有来源写「上游未给出」，不要按同类系统惯例推定。每批在 `doc/内容来源.md` 登记，最终该项是 MANUAL。

## 20. 顶栏不会自动长出来

顶栏只渲染 `.Site.Menus.main`。生成器写 docs 入口，但 `/blog/`、`/albums/` 等一级 section 必须在计划的 `site.menu` 添加。nav 判据会点名漏项；确实不挂的写 `site.menuSkip`。

站点名过长时在 1280px 检查侧边栏品牌折行，不要只看 1920px。

## 21. 交付前最小清单

1. `verify_site.py --selftest` → `SELFTEST_PASS`。
2. `verify_site.py --mode full` → `FAIL=0`。
3. 产物有 `data-td-preset`、六预设菜单、docs 与其他 section 入口。
4. `llms.txt`、搜索索引、`_print/` 存在，links `broken=0`。
5. Mermaid 真解析 `REAL_FAIL=0`。
6. T0Level 无占位，来源清单覆盖具体事实。

## 22. 批处理括号块里的变量会提前展开

在 `if (...)` 中先 `for /f ... set "GOVER=%%V"` 再 `echo %GOVER%`，打印的是解析期值。直接执行命令输出，或把 echo 移出块/启用延迟展开。run.cmd 已避免这一形态。

## 23. 显式 PORT 不要打印 busy

用 `PORT_EXPLICIT` 区分指定端口和自动顺延；只有自动顺延才打 Note。否则用户指定 8799 却看到「8768 被占用」的假提示。

## 24. 重定向中文乱码先查码页

cmd 默认 GBK；run.cmd 的 `chcp 65001` 让重定向日志使用 UTF-8。控制台直看正常时，不要把 GBK 日志当脚本缺陷。

## 25. 端口占用只探测，不杀

先用 CIM `Win32_Process.CommandLine` 确认进程归属，那可能是用户另一个站点。run.cmd 自动顺延；停止服务只杀自己起且核对过的 PID，不按进程名批量杀。

## 26. 图表懒渲染：源码态与失败态要分清

`assets/js/diagram.js` 用 `IntersectionObserver`、`rootMargin: 320px` 在接近视口时加载引擎。截图前先 `scrollIntoView` 或读 `data-td-diagram-state`。解析台直连引擎，绿色不代表页面已经画出；页面未画也不代表语法错误。

## 27. 再烘焙主题必须按字节拷贝

EOL 转换或手工保存会改变 vendored 文件字节，构建可能照过，但 `VENDOR.json` 哈希失配。用字节级拷贝；验收 `VENDOR.json` 的树哈希与 artifact 哈希，必要时再与上游 tag blob 对比。

## 28. 版本判定不要依赖 min_version

v1.9.2 仍不声明 `min_version`。基线判定使用 CHANGELOG 1.9.2 发布记录、v1.9.2 独有文件标记（ribbons/announcement/language-suggest/compare-targets/hugo 项目 partial）与 VENDOR 校验。重新出现 `min_version` 本身就是回归，verifier 会报错。

## 29. 表格属性后置，steps 没有子 shortcode

表格块属性必须写在表格下方紧贴；放上方不绑定也不告警。核对产物开标签的 id/class、`td-table-frame` 与页内 `data-td-table-reader`。

`{{< steps >}}` 的条目是三级标题，不存在 `step` 子 shortcode；误用会直接构建失败。`cards` 有 `card` 子 shortcode，两者不对称。

## 30. baseURL 子路径会造成双前缀

`baseURL: https://docs.example.com/demo/` 配 `relativeURLs: true` 会生成 `./demo/css/...`，从 `/demo/` 请求时变成 `/demo/demo/css/...`。页面 200 但资源 404。baseURL 写根，子路径交给部署目录。

## 31. 手改 hugo.yaml 会被重跑冲掉

`plan_site.py` 从模板重写配置。站点开关写 `site.plan.json` 的 `site.params`（支持嵌套 dict；但模板已有的 `ui` 段不要重复写入，见第 36 条），或使用页面 front matter 的页级覆盖。

## 32. 表格 id 只认 ASCII

规则为 `[A-Za-z][A-Za-z0-9_.:-]*`。中文 id 会被丢弃并 WARN，类与题注仍生效，但锚点失效。给表用 ASCII id，题注可写中文。

## 33. Expo 的 type 要写在相册页

只在 `content/albums/_index.md` 写 `type: expo`，子页仍走默认 single 模板：构建成功但 `data-td-expo-item=0`。把 `type: expo` 写进每个相册页 front matter，并核对产物图片数。

## 34. 纯 CSS 站点样式只走 project.css

站点自定义规则写 `assets/css/project.css` 或 `assets/css/project/*.css`。旧 `assets/scss/_styles_project.scss` 在 v1.9.2 会被忽略并警告；需要表格行内代码折行时修改 project.css，不改主题副本。

## 35. 1.9.x 的顶部提示条默认关闭

`params.ui.announcement`、`language_suggest`、`version_banner` 自 1.9.1 起默认 `false`（1.9.1 之前语言建议/版本通知的口径不同）。单语 `docs` 站一般不需要开启；若在配置里开启 `announcement`，它接受一行 Markdown 文本或 `{ text, id, dismissible, tone, icon }` 对象，不支持的标记会告警并按字面显示。关闭公告记在 `localStorage['td-announcement:<id>']`。

## 36. 不要把 `ui` 塞进 site.params

`plan_site.py` 把 `site.params` 追加为 `params:` 下的同级键。模板里已经有 `params.ui:`（含 `preset` / `preset_menu` 等）；如果在 `site.params` 里再写 `ui:`，生成的 YAML 会出现重复键，可能覆盖掉已有 `ui` 配置。顶层新键（如 `plantuml`、`repo`、`versions`）可以正常追加；需要 `ui` 级开关时先确认合并方式，不要直接写 `site.params.ui`。

## 37. 1.9.x Landing 卡片的链接语义变了

1.9.1 起 Landing `cards` 改为紧凑双段式：带 `url` / `href` 的卡片把标题链接拉伸覆盖整卡，并省略底部冗余的 `link_label` 行动链接；空标题不再生成空卡片标题。旧数据里只靠 `link_label` 表达的关键文案，升级前搬到 `title` 或 `description`。本技能的首页数据（`data/home/zh.yaml` 的 hero/cards/cta）由 `plan_site.py` 维护，不受影响。

## 38. 仓库链接优先用 params.repo

1.9.0 起仓库链接/编辑链接/提交溯源由 `params.repo` 统一配置（URL 字符串或含 `url` / `project_url` / `platform` / `branch` / `subdir` / `urls` 的映射），可识别 GitHub、GitLab、Gitea、Forgejo、Gitee、GitCode。旧 Docsy `github_*` 键仍兼容但只走 GitHub 路由；非 GitHub 平台写映射里的 `platform`。可通过 `site.params` 写顶层 `repo` 键。

## 39. 1.9.x 版本/角色/对照能力不在本技能默认范围内

`params.versions`、Hugo roles、`params.ui.roles`、`params.ui.compare`、`version_link` 属于 1.9.x 原生多版本/多空间能力；本技能的 `plan_site.py` 只生成单语言中文 `docs` 树。需要这些能力时按上游 CHANGELOG 1.9.0/1.9.1 的升级说明单独配置并重新验收，不要假定生成器已经写入相关配置。

## 40. 1.9.2 的 Hugo 0.173 兼容修复

1.9.2 修复仓库 actions 与静态目录链接在无 Hugo 私有文件元数据时的构建问题，并保留 Hugo 0.172.1 的路径与挂载处理；同时修正角色/版本路由与大型 section 的缓存。若旧 Hugo 出现模板/挂载相关报错，先升级到较新的 Hugo 再判断是否主题问题。包内未在本机实测具体 Hugo 版本，换机请以 `hugo version` 与真实构建为准。
