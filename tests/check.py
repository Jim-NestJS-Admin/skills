"""校验技能目录、入口、两份索引和可选的项目源码引用。"""

import argparse
import re
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(workspace):
    workflow = yaml.safe_load((ROOT / ".github/workflows/check.yml").read_text(encoding="utf-8"))
    # PyYAML 按 YAML 1.1 将未加引号的 on 解析为布尔值。
    events = workflow.get("on", workflow.get(True))
    require("pull_request" in events and not events["pull_request"], "开发分支之间的 PR 也须运行校验")
    require(events["push"]["branches"] == ["main"], "推送检查仅在 main 执行")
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
    check(parser.parse_args().workspace)
