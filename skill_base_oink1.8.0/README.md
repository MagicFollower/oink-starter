# OINK v1.8.0 离线技能包

本目录是从 `skill_base_oink1.4.0` 的技能结构复制并升级出的独立技能包，只服务 OINK v1.8.0。仓库根 starter 保持 OINK v1.7.0；`skill_base_oink1.3.2` 与 `skill_base_oink1.4.0` 未修改。

## 来源与校验

| 项 | 值 |
|---|---|
| 上游主题 | `https://github.com/pgsty/oink` |
| tag | `v1.8.0` |
| annotated tag object | `28a5979a64d900bc657acbf3be0c241b2dc62469` |
| commit | `a5c5146bf35dba82b0ff3b3205677c5d0c53b663` |
| 发布日期 | 2026-11-28 |
| 内置主题 | 1,311 文件 / 34,616,542 字节 |
| Go | 1.27.4 |
| Hugo 实测 | 0.170.1 标准版 |

主题按字节复制到 `assets/theme/oink-main/oink-main/`，未携带 `.git`、`__pycache__` 或 `.pyc`。`scripts/scaffold.py` 在复制前校验 v1.8 标记、CHANGELOG 发布记录及 `VENDOR.json`：两棵文件树与全部依赖工件使用 SHA-256 校验。主题源码未经样式修改。

## 与 v1.7 / v1.4 技能包的主要差异

- 纯 CSS：不需要 Hugo Extended、Sass、Node.js、npm 或 PostCSS。
- 六套预设：`paper, slate, github, ink, news, terminal`。
- 主题不再声明最低 Hugo 版本；站点和主题 `go.mod` 均要求 Go 1.27.4。
- 使用 `assets/css/project.css` 作为站点样式入口，旧 SCSS hooks 已退役。
- 增加 `assets/js/media.js` 与 `SOCIAL` callout 检查；旧 `social` shortcode 不可用。
- scaffold/verifier 改为检查 v1.8 标记与 VENDOR 哈希，不再依赖旧 `min_version`。
- 两个最小示例的计划、文档和验收说明已按 v1.8 更新；历史版本对比仍保留，但不作为当前环境要求。

## 快速使用

```bash
python scripts/scaffold.py --out <站点目录>
python scripts/plan_site.py --site <站点目录> --plan <站点目录>/site.plan.json
GOTOOLCHAIN=local GOPROXY=off hugo --cleanDestinationDir
python scripts/verify_site.py --site <站点目录> --plan <站点目录>/site.plan.json --mode skeleton
```

从示例开始：

```bash
python scripts/scaffold.py --out <站点目录>
python scripts/use_example.py --example docs-min --site <站点目录>
# 或 --example gallery-min
```

完整工作流见 `SKILL.md`。正文硬门槛、分批写作和判据映射见 `references/writing-spec.md`。

## 验证结果

2026-11-29，使用 Go 1.27.4 与 Hugo 0.170.1 标准版，所有站点均生成在系统临时目录，构建产物未进入仓库。

```text
scaffold / plan_site / audit_content / check_links / validate_mermaid / use_example --selftest: PASS
verify_site --selftest: SELFTEST_PASS
```

`verify_site --selftest` 对以下负向样本逐一确认 FAIL：缺 v1.8 标记、错误 CHANGELOG 发布记录、VENDOR artifact 损坏、`min_version` 回归、缺 run.cmd/契约标记、缺预设、缺导航、缺交付文档、坏计划、坏审计夹具；恢复后均 PASS。

| 示例 | 构建 | 统一验收 |
|---|---|---|
| docs-min | `Pages=35 Static files=34 ERROR=0` | full：`FAIL=0 MANUAL=2 PASS=8 SKIP=0` |
| gallery-min | `Pages=82 Static files=34 ERROR=0` | skeleton：`FAIL=0 MANUAL=2 PASS=7 SKIP=1` |

两者产物均确认 `theme_files=1311`、`data-td-preset=paper menu=list:6`、链接 `broken=0`。Mermaid 离线真解析：docs-min `TOTAL=3 REAL_FAIL=0 SELFTEST=1/2 SELFTEST_PASS`；gallery-min `TOTAL=0 REAL_FAIL=0 SELFTEST=1/2 SELFTEST_PASS`（该示例没有真实 Mermaid 图）。

MANUAL 项不是通过：Mermaid 仍需在目标页面滚动到图前后核对呈现，内容来源清单仍需人工核对。六预设逐页观感、gallery/Expo 浏览器交互、PlantUML 真渲染与打印图表观感未完成浏览器验收。

## 文件结构

```text
SKILL.md                         工作流与验收口径
scripts/                         骨架、计划、审计、链接、Mermaid、示例与统一验收
references/                      计划 schema、写作映射、主题能力、踩坑清单
assets/scaffold/                 新站模板（含 go.mod/go.sum、run.cmd、project.css）
assets/theme/oink-main/          OINK v1.8.0 离线主题
assets/examples/                 docs-min 与 gallery-min
assets/example-docs/             六份体裁样章
assets/fixtures/                 自证夹具
```

本目录不包含站点构建产物、可执行文件、下载压缩包或依赖缓存。复现验证时请将 Hugo、Go 安装到仓库外，并把验收站点放在仓库外或已忽略目录。
