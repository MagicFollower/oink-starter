"""把一个可离线构建的 Hugo + OINK v1.9.2 站点骨架落到目标目录。

用法：
  python scaffold.py --out <新站目录> [--theme-only] [--scaffold-only] [--force] [--selftest]

主题与模板都是离线载荷。站点身份、首页、导航与文章桩由 plan_site.py 生成。
"""

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
THEME = os.path.join(SKILL, "assets", "theme", "oink-main")
SCAFFOLD = os.path.join(SKILL, "assets", "scaffold")
PLAN_EXAMPLE = os.path.join(SKILL, "assets", "site.plan.example.json")

THEME_BASELINE = "1.9.2"
THEME_ROOT = os.path.join(THEME, "oink-main")

REQUIRED_THEME = (
    "oink-main/theme.toml",
    "oink-main/hugo.yaml",
    "oink-main/CHANGELOG.md",
    "oink-main/VENDOR.json",
    "oink-main/assets/css/td/presets.css",
    "oink-main/assets/css/td/media.css",
    "oink-main/layouts/_partials/head-css.html",
    "oink-main/layouts/_partials/preset-config.html",
    "oink-main/layouts/_markup/render-blockquote-alert.html",
    "oink-main/assets/third_party/mermaid/mermaid.min.js",
)

THEME_MARKERS = (
    "oink-main/assets/css/td/ribbons.css",
    "oink-main/assets/js/announcement.js",
    "oink-main/assets/js/language-suggest.js",
    "oink-main/assets/js/compare-targets.js",
    "oink-main/layouts/_partials/hugo/project-mounts.html",
)


def copy_tree(src, dst, force=False):
    made, skipped = 0, 0
    for dirpath, _, files in os.walk(src):
        rel = os.path.relpath(dirpath, src)
        for f in files:
            s = os.path.join(dirpath, f)
            d = os.path.join(dst, rel, f) if rel != "." else os.path.join(dst, f)
            if os.path.exists(d) and not force:
                skipped += 1
                continue
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(s, d)
            made += 1
    return made, skipped


def count_files(root):
    return sum(len(fs) for _, _, fs in os.walk(root))


def tree_digest(root, base=None):
    digest = hashlib.sha256()
    files = sorted(os.path.join(dp, f) for dp, _, fs in os.walk(root) for f in fs)
    for path in files:
        rel = os.path.relpath(path, base or root).replace(os.sep, "/").encode("utf-8")
        with open(path, "rb") as f:
            content = f.read()
        digest.update(len(rel).to_bytes(8, "big"))
        digest.update(rel)
        digest.update(len(content).to_bytes(8, "big"))
        digest.update(content)
    return len(files), digest.hexdigest()


def vendor_problems(theme_root):
    try:
        with io.open(os.path.join(theme_root, "VENDOR.json"), encoding="utf-8") as f:
            manifest = json.load(f)
    except (OSError, ValueError) as exc:
        return ["VENDOR.json 无法读取：%s" % exc]
    if manifest.get("schema") != 1 or manifest.get("hash") != "sha256":
        return ["VENDOR.json schema/hash 不符"]
    problems = []
    for tree in manifest.get("trees", []):
        path = tree.get("path", "")
        if not path or os.path.isabs(path) or ".." in path.replace("\\", "/").split("/"):
            problems.append("非法 tree path：%r" % path)
            continue
        root = os.path.join(theme_root, path)
        files, digest = tree_digest(root, theme_root)
        if files != tree.get("files") or digest != tree.get("sha256"):
            problems.append("%s 文件数或 SHA-256 不符" % path)
    checked = 0
    for dep in manifest.get("dependencies", []):
        for artifact in dep.get("artifacts", []):
            rel = artifact.get("path", "")
            if not rel or os.path.isabs(rel) or ".." in rel.replace("\\", "/").split("/"):
                problems.append("非法 artifact path：%r" % rel)
                continue
            path = os.path.join(theme_root, rel)
            if not os.path.isfile(path):
                problems.append("缺 artifact：%s" % rel)
                continue
            with open(path, "rb") as f:
                digest = hashlib.sha256(f.read()).hexdigest()
            if digest != artifact.get("sha256"):
                problems.append("artifact SHA-256 不符：%s" % rel)
            checked += 1
    return problems


def check_theme():
    missing = [p for p in REQUIRED_THEME if not os.path.isfile(os.path.join(THEME, p))]
    if missing:
        return "主题副本不完整，缺：%s" % "、".join(missing)
    markers = [p for p in THEME_MARKERS if not os.path.isfile(os.path.join(THEME, p))]
    if markers:
        return "主题不是 OINK %s 基线：缺 v1.9.2 独有文件 %s" % (THEME_BASELINE, "、".join(markers))
    with io.open(os.path.join(THEME, "oink-main", "CHANGELOG.md"), encoding="utf-8") as f:
        changelog = f.read()
    if not re.search(r"^## \[%s\] — \d{4}-\d{2}-\d{2}$" % re.escape(THEME_BASELINE), changelog, re.M):
        return "CHANGELOG.md 找不到 v%s 发布记录" % THEME_BASELINE
    with io.open(os.path.join(THEME, "oink-main", "theme.toml"), encoding="utf-8") as f:
        if re.search(r"^\s*min_version\s*=", f.read(), re.M):
            return "OINK v1.9.2 不应声明 min_version；主题副本口径不一致"
    problems = vendor_problems(os.path.join(THEME, "oink-main"))
    if problems:
        return "VENDOR.json 校验失败：%s" % "；".join(problems[:5])
    return None


def scaffold(out, force=False, theme_only=False, scaffold_only=False):
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    err = check_theme()
    if err:
        print("FAIL " + err)
        return 1
    if not scaffold_only:
        dst = os.path.join(out, "oink-main")
        made, skipped = copy_tree(THEME, dst, force)
        print("theme -> %s  copied=%d skipped=%d files=%d" % (dst, made, skipped, count_files(dst)))
    if not theme_only:
        made, skipped = copy_tree(SCAFFOLD, out, force)
        print("scaffold -> %s  copied=%d skipped=%d" % (out, made, skipped))
        plan = os.path.join(out, "site.plan.json")
        if not os.path.exists(plan) or force:
            shutil.copyfile(PLAN_EXAMPLE, plan)
            print("plan -> %s  copied=1" % plan)
        else:
            print("plan -> %s  kept（已存在）" % plan)
    print("next: 编辑 %s，然后运行" % os.path.join(out, "site.plan.json"))
    print('  python "%s" --site "%s" --plan "%s"' % (
        os.path.join(HERE, "plan_site.py"), out, os.path.join(out, "site.plan.json")))
    return 0


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def make_vendor_fixture(theme_root):
    trees = []
    for rel in ("assets/third_party", "static/webfonts"):
        root = os.path.join(theme_root, *rel.split("/"))
        files, digest = tree_digest(root, theme_root)
        trees.append({"path": rel, "files": files, "sha256": digest})
    write(os.path.join(theme_root, "assets", "third_party", "mermaid", "mermaid.min.js"), "/* mermaid */\n")
    trees[0] = {"path": trees[0]["path"], **dict(zip(("files", "sha256"), tree_digest(
        os.path.join(theme_root, "assets", "third_party"), theme_root)))}
    path = os.path.join(theme_root, "assets", "third_party", "mermaid", "mermaid.min.js")
    with open(path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    write(os.path.join(theme_root, "VENDOR.json"), json.dumps({
        "schema": 1, "hash": "sha256", "trees": trees,
        "dependencies": [{"name": "mermaid", "artifacts": [
            {"path": "assets/third_party/mermaid/mermaid.min.js", "sha256": digest}]}],
    }))


def gate_bites(probe_dir):
    global THEME
    saved = THEME
    results = []
    try:
        old = os.path.join(probe_dir, "old")
        for rel in REQUIRED_THEME:
            path = os.path.join(old, *rel.split("/"))
            write(path, 'name = "OINK"\n')
        write(os.path.join(old, "oink-main", "CHANGELOG.md"), "# Changelog\n\n## [1.9.2] — 2026-12-26\n")
        THEME = old
        results.append(("缺 v1.9.2 标记 -> FAIL", check_theme() is not None))

        good = os.path.join(probe_dir, "good")
        for rel in tuple(REQUIRED_THEME) + tuple(THEME_MARKERS):
            write(os.path.join(good, *rel.split("/")), "/* v1.9.2 */\n")
        write(os.path.join(good, "oink-main", "theme.toml"), 'name = "OINK"\n')
        write(os.path.join(good, "oink-main", "CHANGELOG.md"),
              "# Changelog\n\n## [1.9.2] — 2026-12-26\n")
        make_vendor_fixture(os.path.join(good, "oink-main"))
        write(os.path.join(good, "oink-main", "theme.toml"), 'name = "OINK"\n')
        THEME = good
        results.append(("v1.9.2 + VENDOR 完整 -> PASS", check_theme() is None))

        artifact = os.path.join(good, "oink-main", "assets", "third_party", "mermaid", "mermaid.min.js")
        write(artifact, "/* corrupted */\n")
        results.append(("vendor artifact 被改 -> FAIL", check_theme() is not None))
        make_vendor_fixture(os.path.join(good, "oink-main"))
        write(os.path.join(good, "oink-main", "theme.toml"), 'name = "OINK"\nmin_version = "0.168.0"\n')
        results.append(("min_version 回归 -> FAIL", check_theme() is not None))
    finally:
        THEME = saved
    return results


def selftest():
    root = os.environ.get("OINK_DOC_TMP") or os.path.join(os.getcwd(), ".tmp")
    os.makedirs(root, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="oink-scaffold-", dir=os.path.abspath(root))
    try:
        out = os.path.join(tmp, "site")
        rc1 = scaffold(out, force=False)
        theme_files = count_files(os.path.join(out, "oink-main"))
        src_files = count_files(THEME)
        scaffold_ok = all(os.path.isfile(os.path.join(out, p)) for p in (
            "go.mod", "LICENSE", "run.cmd", "doc/技术文档编写规范.md", "doc/运行与构建（T0Level）.md",
            "assets/css/project.css"))
        plan_ok = os.path.isfile(os.path.join(out, "site.plan.json"))
        rc2 = scaffold(out, force=False)
        kept = os.path.isfile(os.path.join(out, "site.plan.json"))
        bites = gate_bites(os.path.join(tmp, "gate-probe"))
        bites_ok = all(hit for _, hit in bites)
        ok = (rc1 == 0 and rc2 == 0 and theme_files == src_files and src_files == 1500
              and scaffold_ok and plan_ok and kept and bites_ok)
        print("selftest: rc1=%d rc2=%d theme_files=%d src_files=%d scaffold_ok=%s plan_ok=%s "
              "rerun_kept=%s" % (rc1, rc2, theme_files, src_files, scaffold_ok, plan_ok, kept))
        for label, hit in bites:
            print("gate_probe: %-28s %s" % (label, "OK" if hit else "MISS"))
        print("SELFTEST_PASS" if ok else "SELFTEST_INVALID")
        return 0 if ok else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--theme-only", action="store_true")
    ap.add_argument("--scaffold-only", action="store_true")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的同名文件")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if not a.out:
        print("FAIL 需要 --out（或 --selftest）")
        sys.exit(2)
    sys.exit(scaffold(a.out, a.force, a.theme_only, a.scaffold_only))


if __name__ == "__main__":
    main()
