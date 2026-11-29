# OINK Starter

用 [OINK](https://oink.pgsty.com/) 和 Hugo 给开源项目搭文档站的最小可用骨架：自带英文、简体中文、法文三套首页，Blog、Docs、Book 三类内容，以及一条严格的生产构建命令。

仓库里不含任何真实项目的品牌、文档、分析账号、评论仓库或回归套件。Google Analytics 与 Giscus 的配置整块保持注释状态，你不主动启用就一段都不会加载。

> 本仓库是 [pgsty/oink-starter](https://github.com/pgsty/oink-starter) 的本地分叉，与上游有两处差异：部署工作流已删除（见「部署」一节），仓库内另附一份文档站复刻技能（见「附带技能」一节）。上游英文说明保留在 `README_en.md`。

## 三步跑起来

从你自己的仓库地址开始：

```bash
git clone https://github.com/YOU/YOUR-REPOSITORY.git
cd YOUR-REPOSITORY
hugo server
```

打开 <http://localhost:1313/>。首次构建会联网拉取钉住的 OINK Hugo Module（`go.mod` 里是 `github.com/pgsty/oink v1.7.0`）。

构建需要 Git、Go 1.27.4 及以上，以及 Hugo 0.169.0 或更新版本（任意版本均可）。OINK 1.7.0 使用纯 CSS，不需要 Sass 编译器、Node.js 或 npm。

## 改成你自己的

默认站点不改任何东西也能构建。真要做自己的项目，先只动这三处：

1. `hugo.yaml` 顶部的 `Project Name` 与 `https://example.org/`。
2. 替换 `data/home/` 下的 `en.yaml`、`zh.yaml`、`fr.yaml` 三份精简首页数据。
3. 重写或删除 `content/` 下的示例页。

站名只用了同一个 YAML 锚点（`title: &siteTitle`，三种语言各自 `title: *siteTitle`），改一次三语同变。导航跟着各栏目的译文 `_index` 页面走，重命名栏目不用另外维护第二份菜单树。`assets/icons/logo.svg` 与 `static/favicon.svg` 只在手上真有品牌素材时才替换。

常用可选项已经在 `hugo.yaml` 里分组注释好：仓库链接（`github_repo`、`github_branch`）、Giscus（`comments`）、Google Analytics（`services.googleAnalytics`）、主题色（`ui.theme_color`）、字体（`ui.typography`）、图片缩放（`ui.image_zoom`）、分享（`ui.share`）、页脚反馈（`ui.feedback`）、logo 与 wordmark、页面宽度（`page_width`）。要真的运营那个第三方服务时，才把对应整块的注释去掉。

## 内容地图

```text
content/
├── blog/
│   ├── post/          文章
│   └── design/        设计说明与决策
├── release/           发布公告
├── docs/
│   ├── introduction/
│   ├── get-started/
│   ├── tutorial/
│   └── reference/
└── book/              讲本模板自己的一本小书
```

英文正文以 `.md` 结尾，中文与法文同名并排，后缀是 `.zh.md` 与 `.fr.md`。译文与原文放在一起，显式标题 ID（`## Tools {#tools}` 这种写法）要逐条对齐。

## 语言配置档

根目录 `hugo.yaml` 同时启用英文、中文、法文。另备两份可直接覆盖的配置档：

```bash
cp examples/hugo.single.yaml hugo.yaml     # 只留英文（disableLanguages: [zh, fr]）
cp examples/hugo.bilingual.yaml hugo.yaml  # 英文 + 中文（disableLanguages: [fr]）
```

两份都保留未启用语言的声明，Hugo 因此仍认得对应后缀并安全忽略其内容。下次换配置档前，先用 Git 把三语配置取回来。

## 构建与验收

写作时预览：

```bash
hugo server
```

部署前先跑一遍生产构建：

```bash
hugo --cleanDestinationDir --gc --minify --environment production \
  --printPathWarnings
```

产物 `public/` 以及 `resources/`、`.hugo_cache/`、`.hugo_build.lock` 都已在 `.gitignore` 里，不要提交。OINK 1.7.0 使用纯 CSS，不需要 Sass 编译器；保留构建告警并逐条检查，不要启用 `--panicOnWarning` 或 `HUGO_PANICONWARNING`。

## 部署

上游的 `.github/workflows/github-pages.yaml` 与 `.github/workflows/cloudflare-pages.yaml` 已在本仓库删除（提交 `ac422c2 移除workflows`），所以现在没有推送即部署的流水线。两条路：

手动部署：先跑上面那条生产构建命令，再把生成的 `public/` 交出去——GitHub Pages 把来源设为分支（例如把 `public/` 推到 `gh-pages`）后由 Pages 直接发布，Cloudflare Pages 用 Direct Upload 上传这个目录。

如需恢复上游工作流，可从本次合并的上游提交取回，核对后再提交：

```bash
mkdir -p .github/workflows
git show 7402ffa:.github/workflows/github-pages.yaml > .github/workflows/github-pages.yaml
git show 7402ffa:.github/workflows/cloudflare-pages.yaml > .github/workflows/cloudflare-pages.yaml
```

这两份工作流使用 Go 1.27.4 和当前 Hugo 版本（任意版本），先执行 `go mod download github.com/pgsty/oink`，再跑同一条带 `--printPathWarnings` 的生产构建。GitHub Pages 需要把 **Settings → Pages** 的来源选为 **GitHub Actions**，构建时会用 `actions/configure-pages` 计算项目子路径并覆盖 `--baseURL`。Cloudflare 走 Direct Upload（`cloudflare/wrangler-action@v4`），需要 `CLOUDFLARE_ACCOUNT_ID` 与 `CLOUDFLARE_API_TOKEN` 两个 secret（token 权限为 Account → Cloudflare Pages → Edit）；项目名默认取仓库名，可用仓库变量 `CLOUDFLARE_PROJECT_NAME` 覆盖；canonical 地址默认 `https://<project>.pages.dev/`，挂自定义域名时设 `CLOUDFLARE_SITE_URL`；只有设了 `CLOUDFLARE_PAGES_ENABLED=true` 才每次推送 `main` 自动部署，否则手动触发。同一个 Pages 项目要么用 Cloudflare 的 Git 集成、要么用这份 Direct Upload 工作流，不要两个一起。

## 附带技能

仓库内附两份 `replicate-doc-site` 技能（上游没有，本仓库自加），把既有文档站（Docusaurus、VitePress、GitBook、自站）整站复刻成本地 Hugo + OINK 站点。两份结构完全相同，只是内置的 OINK 主题副本与版本相关事实不同，按目标主题版本二选一：

- `skill_base_oink1.3.2/` —— **OINK v1.3.2 基线（新项目默认）**：Hugo Extended ≥0.166.0、Go 1.27.0。
- `skill_base_oink1.0.0/` —— OINK v1.0.0 基线：Hugo Extended ≥0.160.1，需要旧版主题行为时用。

每份技能里：`SKILL.md` 是流程主文；`scripts/` 下是 `scaffold.py`、`check_coverage.py`、`audit_structure.py`、`matrix_check.py`、`verify_all.py` 等判据脚本；`references/` 是写作规范、覆盖矩阵口径与主题能力清单；`assets/` 带骨架模板、六份体裁样章、会自己失败的夹具，以及一份离线主题副本。用之前先跑 `python scripts/verify_all.py --selftest`——判据要先证明会红，它的绿色才算结论。两份技能各自的版本口径见其目录下 `README.md`。

## 上线前检查

部署成功后，打开 `/`、`/zh/`、`/fr/`，并在桌面和移动视口下分别抽查 Blog、Docs、Book 的代表页面。

## 什么叫做完了

本地构建成功、改动已提交、分支已推送、工作流转绿、公网渲染正确，是五道各自独立的闸门。部署后要逐个打开 `/`、`/zh/`、`/fr/`，再从 Blog、Docs、Book 各抽一页，桌面和移动端各看一遍。

## 许可

MIT。采用本模板时，把 `LICENSE` 的通用版权声明（现为 `The contributors`）与 `hugo.yaml` 里的 `copyright.authors` 换成你自己的。

## 本地主题开发

与 OINK 主题仓库并列 checkout 时，可运行 `make dev`（或 `make dev THEME_DIR=/path/to/oink`）。`make serve` 与 `make build` 始终使用已发布的模块版本，不启用本地主题替换。
