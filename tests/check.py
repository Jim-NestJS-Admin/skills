"""校验技能目录、入口、两份索引和可选的项目源码引用。"""

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml


ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_content(root):
    commands = set()
    for path in [*root.glob("README*.md"), *(root / "skills").rglob("*.md")]:
        text = path.read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)\s]+)\)", text):
            url = urlsplit(link)
            if url.scheme in ("http", "https", "mailto") or link.startswith("#"):
                continue
            dest = (path.parent / unquote(url.path)).resolve()
            require(not url.scheme and not url.netloc and dest.is_relative_to(root.resolve())
                    and dest.is_file(), f"{path} 相对链接无效 {link}")
        commands.update(re.findall(r"\bpnpm jim ([a-z][\w-]*)", text))
        if "test:e2e" in text or ".e2e-spec.ts" in text:
            before = re.split(r"test:e2e|\.e2e-spec\.ts", text, 1)[0]
            for term in ("DB_TEST_NAME", "_test", "获准清空", "Redis", "外发"):
                require(term in before, f"{path} 测试前缺少 {term}")
    specs = sorted((root / "skills").glob("*/references/*.json"))
    require(specs, "缺少业务示例")
    for spec in specs:
        obj = json.loads(spec.read_text(encoding="utf-8"))
        require(obj.get("version") == 1 and isinstance(obj.get("fields"), list)
                and obj["fields"] and obj.get("moduleName") and obj.get("businessName"),
                f"{spec} 不是可预览的模块规格")
    return commands, specs


def check_cli(workspace, commands, specs):
    server = workspace.resolve() / "server"
    binary = server / "dist/scripts/jim.js"

    def run(cwd, *args):
        result = subprocess.run(["node", str(binary), *args], cwd=cwd, check=True,
                                capture_output=True, encoding="utf-8", timeout=60)
        return json.loads(result.stdout)

    help_text = run(server, "--help")["help"]
    supported = {part.split()[0] for part in help_text.split("jim -- ", 1)[1].split(" | ")}
    require(not commands - supported, f"未知 Jim 命令 {sorted(commands - supported)}")
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path(tmp) / "server"
        cwd.mkdir()
        for spec in specs:
            relative = spec.relative_to(ROOT)
            for base, prefix in [(cwd.parent, "../"), (cwd, "")]:
                target = base / ".agents" / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                source = spec if prefix else server / ".agents" / relative
                require(json.loads(source.read_text(encoding="utf-8")) ==
                        json.loads(spec.read_text(encoding="utf-8")), f"示例版本漂移 {relative}")
                shutil.copyfile(source, target)
                result = run(cwd, "plan", prefix + ".agents/" + relative.as_posix(), "--approval")
                require(result.get("valid") is True, f"示例无法规划 {relative}")
                if spec.name == "module.json":
                    module = result.get("module", {})
                    require(module.get("command") == "pnpm jim module init fulfillment-order fulfillment/order"
                            and module.get("shared") == ["mysql", "redis"]
                            and module.get("runtimeVerified") is False and "service" not in result,
                            "整模块规划必须独立于纯计算服务")
                if spec.name == "service.json":
                    service = result.get("service", {})
                    require(service.get("command") == "pnpm jim service init warehouse-parcel warehouse/warehouse-parcel"
                            and service.get("permission") in result["permissions"]
                            and service.get("runtimeVerified") is False, "独立服务规划与权限声明不一致")
                if spec.name == "receiving.json":
                    doc = result["document"]
                    require(doc["preventSelfReview"] and doc["pricing"]["scale"] == 2
                            and "stockPosting" not in doc["pricing"], "通用核价结果包含示例专属字段")
        for lang in ("zh", "en"):
            for topic in ("plugin", "service", "module"):
                extra = Path(f"skills/jim-crud/references/{topic}.{lang}.md")
                ref = (ROOT / extra).read_text(encoding="utf-8")
                require(ref == (server / ".agents" / extra).read_text(encoding="utf-8"),
                        f"独立服务指南版本漂移 {topic} {lang}")
                guide = run(cwd, "read", topic, "--lang", lang)
                require(guide["text"] == ref.split("\n", 1)[1].strip() and guide["next"] is None,
                        f"本地服务指南与技能不一致 {topic} {lang}")
            rel = Path(f"skills/jim-crud/references/guide.{lang}.md")
            guide = (ROOT / rel).read_text(encoding="utf-8")
            require(all(item in guide for item in ('--lang en', '"lang": "en"', 'preview_spec', 'write_spec')),
                    f"预览与写入语言参数缺失 {lang}")
            require(guide == (server / ".agents" / rel).read_text(encoding="utf-8"),
                    f"指南版本漂移 {lang}")
            require("pnpm jim plan ../.agents/skills/jim-crud/references/inspection.json --approval" in guide,
                    f"巡检示例安装路径不一致 {lang}")
    print(f"已验证 {len(commands)} 个 CLI 子命令、{len(specs)} 个规格和两种安装路径")


def check(workspace, cli=False):
    commands, specs = check_content(ROOT)
    if cli:
        require(workspace, "--cli 需要 --workspace 和已构建的后端")
        check_cli(workspace, commands, specs)
    workflow = yaml.safe_load((ROOT / ".github/workflows/check.yml").read_text(encoding="utf-8"))
    # PyYAML 按 YAML 1.1 将未加引号的 on 解析为布尔值。
    events = workflow.get("on", workflow.get(True))
    require("pull_request" in events and not events["pull_request"], "开发分支之间的 PR 也须运行校验")
    require(set(events) == {"push", "pull_request"}, "请复核新增触发条件")
    require(events["pull_request"] in (None, {}) and events["push"] == {"branches": ["main"]}, "PR 不限目标分支，推送仅允许 main")
    job = workflow["jobs"]["skills"]
    require("if" not in job and all("if" not in step for step in job["steps"]), "不得跳过分支间 PR 的技能校验")
    require(any("--workspace ." in step.get("run", "") and "--cli" in step.get("run", "")
                for step in job["steps"]), "CI 须验证配套仓库和 CLI 示例")
    if workspace and (workspace / "doc/.github/workflows/pages.yml").is_file():
        pages = yaml.safe_load((workspace / "doc/.github/workflows/pages.yml").read_text(encoding="utf-8"))
        triggers = pages.get("on", pages.get(True))
        require(triggers == {"push": {"branches": ["main"]}, "pull_request": None, "workflow_dispatch": None}, "文档事件范围变更")
        build, deploy = pages["jobs"]["build"], pages["jobs"]["deploy"]
        gate = "github.ref == 'refs/heads/main' && (github.event_name == 'push' || github.event_name == 'workflow_dispatch')"
        uploads = [s for s in build["steps"] if s.get("uses", "").startswith("actions/upload-pages-artifact@")]
        require("if" not in build and len(uploads) == 1 and uploads[0].get("if") == gate, "文档构建或上传条件变更")
        require(deploy.get("if") == gate and deploy["needs"] == "build", "Pages 发布条件变更")
    folders = {p.name: p for p in (ROOT / "skills").iterdir() if p.is_dir()}
    require(folders, "技能目录为空")
    for readme in ("README.md", "README.en.md"):
        index = (ROOT / readme).read_text(encoding="utf-8")
        links = re.findall(r"\(skills/([^/]+)/SKILL\.md\)", index)
        require(sorted(links) == sorted(folders), f"{readme} 缺少、重复或多列了技能")
    paths = set()
    for name, folder in sorted(folders.items()):
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
        header, data, body = text.split("---\n", 2)
        meta = yaml.safe_load(data)
        require(not header and re.fullmatch(r"jim-[a-z]+(-[a-z]+)*", name), name)
        require(meta["name"] == name and len(name) <= 64, name)
        require(0 < len(meta["description"].strip()) <= 1024, name)
        require(body.strip() and "[TODO" not in text, name)
        ui = yaml.safe_load((folder / "agents/openai.yaml").read_text(encoding="utf-8"))
        interface = ui["interface"]
        require(interface["display_name"].strip(), name)
        require(25 <= len(interface["short_description"]) <= 64, name)
        require("$" + name in interface["default_prompt"].split(), name)
        paths.update(re.findall(r"`((?:server|admin)/[\w./-]+)`", body))
    if workspace:
        require(paths, "未发现源码引用")
        for path in sorted(paths):
            require((workspace / path).exists(), f"找不到源码入口 {path}")
        print(f"已检查 {len(paths)} 个源码入口")
    print(f"已检查 {len(folders)} 项技能和中英文索引")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, help="同时包含 server 和 admin 的目录")
    parser.add_argument("--cli", action="store_true", help="在可信开发副本用已构建的后端验证规格")
    args = parser.parse_args()
    check(args.workspace, args.cli)
