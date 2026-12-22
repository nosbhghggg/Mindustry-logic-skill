from __future__ import annotations

import json
import re
from pathlib import Path

from lint_mlog import instruction_doc_issues, lint_file


ROOT = Path(__file__).resolve().parent.parent
SOURCE_ROOT = ROOT / "logic skill"
MIN_TOPIC_LINES = 40  # 兜底网，只拦最明显的碎片；通过它不等于满足 AGENTS.md §3.3 的粒度判据
NAVIGATION_OWNER = Path("logic skill") / "00_基础" / "01_运行环境.md"  # AGENTS.md §4：唯一允许跨目录导航的内容篇
PENDING_MARKER = re.compile(r"^\s*#\s*TO DO\b", re.MULTILINE)  # 在编文档，跳过全部校验


def scoped_directories() -> list[Path]:
    """按 NN_ 前缀自动发现分类目录，避免目录增删后校验范围静默失效。"""
    return sorted(
        path
        for path in SOURCE_ROOT.iterdir()
        if path.is_dir() and re.fullmatch(r"\d{2}_.+", path.name)
    )


def metadata(path: Path) -> dict[str, str] | None:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---":
        return None
    try:
        end = lines.index("---", 1)
    except ValueError:
        return None
    result = {}
    for line in lines[1:end]:
        if ":" in line:
            key, value = line.split(":", 1)
            result[key.strip()] = value.strip()
    return result


def main() -> int:
    schema = json.loads((ROOT / "schema" / "v160.5.json").read_text(encoding="utf-8"))
    source_root = SOURCE_ROOT
    scopes = scoped_directories()
    documents = []
    code_files = []
    for directory in scopes:
        documents.extend(directory.rglob("*.md"))
        code_files.extend(directory.rglob("*.mlog"))
    documents = sorted(set(documents))
    code_files = sorted(set(code_files))
    pending = [path for path in documents if PENDING_MARKER.search(path.read_text(encoding="utf-8"))]
    pending_set = set(pending)
    documents = [path for path in documents if path not in pending_set]
    issues = []

    for path in documents:
        meta = metadata(path)
        relative = path.relative_to(ROOT)
        if meta is None:
            issues.append(f"{relative}:1: 缺少 YAML 元数据")
            continue
        if meta.get("mindustry") not in ('"160.5"', "160.5"):
            issues.append(f"{relative}:1: mindustry 必须为 160.5")
        if meta.get("kind") not in ("instruction", "example", "topic"):
            issues.append(f"{relative}:1: kind 无效")
        checks = meta.get("checks", "")
        if not re.fullmatch(r"\[(?:source|parser|simulation|game)(?:,\s*(?:source|parser|simulation|game))*\]", checks):
            issues.append(f"{relative}:1: checks 必须列出实际完成的验证")
        if meta.get("gameVerified") not in ("true", "false"):
            issues.append(f"{relative}:1: gameVerified 必须为 true/false")
        if meta.get("gameVerified") == "true" and "game" not in checks:
            issues.append(f"{relative}:1: gameVerified=true 时 checks 必须包含 game")

        text = path.read_text(encoding="utf-8")
        if meta.get("kind") == "topic" and len(text.splitlines()) < MIN_TOPIC_LINES:
            issues.append(
                f"{relative}:1: topic 少于 {MIN_TOPIC_LINES} 行，内容撑不起独立一篇，应并入最近的上位文档"
            )
        if any(part.startswith("0_专题") for part in relative.parts) and meta.get("kind") != "topic":
            issues.append(f"{relative}:1: 0_专题/ 下的文档 kind 必须为 topic")
        if any(part.startswith("1_专题案例") for part in relative.parts) and meta.get("kind") == "instruction":
            issues.append(f"{relative}:1: 1_专题案例/ 下不得放 instruction 文档")
        if relative != NAVIGATION_OWNER:
            for target in re.findall(r"\[[^\]]*\]\(([^)]+\.md)\)", text):
                issues.append(f"{relative}:1: 内容篇不得链接其他文档：{target}")
        if meta.get("kind") == "instruction":
            issues.extend(str(issue) for issue in instruction_doc_issues(text, schema, str(relative)))

    for directory in scopes:
        for path in directory.rglob("*.txt"):
            issues.append(f"{path.relative_to(ROOT)}:1: 代码真源必须使用 .mlog 扩展名")

    for path in sorted(documents + code_files):
        issues.extend(str(issue) for issue in lint_file(path, schema))

    skill = ROOT / "SKILL.md"
    if not skill.exists():
        issues.append("SKILL.md:1: 文件不存在")
    else:
        lines = skill.read_text(encoding="utf-8").splitlines()
        if len(lines) >= 500:
            issues.append("SKILL.md:1: 正文必须少于 500 行")
        meta = metadata(skill)
        if not meta or not re.fullmatch(r"[a-z0-9-]+", meta.get("name", "")) or not meta.get("description"):
            issues.append("SKILL.md:1: 缺少合法 name/description")

    for path in pending:
        print(f"SKIP {path.relative_to(ROOT)}: 含 # TO DO，跳过校验")
    for issue in issues[:300]:
        print(issue)
    if len(issues) > 300:
        print(f"... {len(issues) - 300} more issues")
    print(
        f"{'FAIL' if issues else 'OK'} documents={len(documents)} "
        f"codeFiles={len(code_files)} skipped={len(pending)} issues={len(issues)}"
    )
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
