from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Issue:
    source: str
    line: int
    message: str

    def __str__(self) -> str:
        return f"{self.source}:{self.line}: {self.message}"


def tokenize(line: str) -> list[str]:
    tokens = []
    current = []
    quoted = False
    escaped = False
    for char in line.strip():
        if quoted:
            current.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
            current.append(char)
        elif char == "#":
            break
        elif char.isspace():
            if current:
                tokens.append("".join(current))
                current = []
        else:
            current.append(char)
    if current:
        tokens.append("".join(current))
    return tokens


def lint_code(text: str, schema: dict, source: str = "<memory>", line_offset: int = 0) -> list[Issue]:
    issues: list[Issue] = []
    labels: dict[str, int] = {}
    jumps: list[tuple[str, int]] = []
    last_label_line: int | None = None
    label_scope = False

    for line_number, raw in enumerate(text.splitlines(), 1):
        tokens = tokenize(raw)
        if not tokens:
            continue
        display_line = line_number + line_offset
        last_label_line = None
        if len(tokens) == 1 and tokens[0].endswith(":"):
            label = tokens[0][:-1]
            if raw[:1].isspace():
                issues.append(Issue(source, display_line, "标签必须顶格"))
            if label in labels:
                issues.append(Issue(source, display_line, f"重复标签：{label}"))
            labels[label] = display_line
            last_label_line = display_line
            label_scope = True
            continue

        if label_scope and not raw.startswith("    "):
            issues.append(Issue(source, display_line, "标签后的指令必须缩进 4 个空格"))
        if raw.startswith("\t"):
            issues.append(Issue(source, display_line, "缩进不能使用 tab"))

        instruction = tokens[0]
        spec = schema["instructions"].get(instruction)
        if spec is None:
            issues.append(Issue(source, display_line, f"未知指令：{instruction}"))
            continue
        params = spec["tokens"]
        if instruction == "jump":
            if len(tokens) < 3:
                issues.append(Issue(source, display_line, "jump 至少需要目标和条件"))
                continue
            operation = tokens[2]
            expected = 5
            if len(tokens) != expected:
                issues.append(Issue(source, display_line, f"jump {operation} 应有 {expected} 个 token，实际 {len(tokens)}"))
                continue
            destination = tokens[1]
            if destination.isdigit():
                issues.append(Issue(source, display_line, "禁止数值 jump，改用标签"))
            else:
                jumps.append((destination, display_line))
            if operation not in schema["enums"].get("ConditionOp", []):
                issues.append(Issue(source, display_line, f"非法 ConditionOp：{operation}"))
            continue

        expected = len(params) + 1
        if len(tokens) != expected:
            issues.append(Issue(source, display_line, f"{instruction} 应有 {expected} 个 token，实际 {len(tokens)}"))
            continue
        for token, parameter in zip(tokens[1:], params):
            if parameter["kind"] == "enum":
                allowed = schema["enums"].get(parameter["enum"], [])
                if allowed and token not in allowed:
                    issues.append(Issue(source, display_line, f"非法 {parameter['enum']}：{token}"))
            elif parameter["kind"] == "bool":
                if token not in ("true", "false"):
                    issues.append(Issue(source, display_line, f"{parameter['name']} 必须是字面量 true/false：{token}"))

    if last_label_line is not None:
        issues.append(Issue(source, last_label_line, "标签下方没有指令（标签踩空）"))
    for destination, line in jumps:
        if destination not in labels:
            issues.append(Issue(source, line, f"未定义标签：{destination}"))
    return issues


def markdown_blocks(text: str, schema: dict, source: str) -> list[Issue]:
    issues = []
    inside = False
    buffer: list[str] = []
    start = 0
    for line_number, line in enumerate(text.splitlines() + ["```"], 1):
        if line.strip().startswith("```"):
            if inside:
                code = "\n".join(buffer)
                meaningful = [tokens for tokens in map(tokenize, buffer) if tokens]
                executable = any(tokens[0] in schema["instructions"] or tokens[0].endswith(":") for tokens in meaningful)
                if executable and "<" not in code and "..." not in code:
                    issues.extend(lint_code(code, schema, source, start))
                inside = False
            else:
                inside = True
                buffer = []
                start = line_number
        elif inside:
            buffer.append(line)
    return issues


def lint_file(path: Path, schema: dict) -> list[Issue]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".md":
        return markdown_blocks(text, schema, str(path))
    return lint_code(text, schema, str(path))


REQUIRED_SECTIONS = ("导出格式", "参数", "行为", "必要注意事项")
BANNED_SECTIONS = {"文本格式", "作用", "示例", "代码示例", "可导入风格示例", "未验证内容", "源码依据", "注意"}
TITLE_PATTERN = re.compile(r"# \d{2} - [A-Za-z][A-Za-z ]*（[^）]+）")
INLINE_PATTERN = re.compile(r"`([^`\n]+)`")
TOKEN_LINE_PATTERN = re.compile(r"共\s*(\d+)\s*个 token")
LINK_PATTERN = re.compile(r"\[[^\]]*\]\([^)]*\)")
DOC_REF_PATTERN = re.compile(r"\.md|\.mlog|详见|参见|另见")


def inline_statement_issue(span: str, schema: dict) -> str | None:
    if any(symbol in span for symbol in ("=", "<", ">", "...")):
        return None
    tokens = span.split()
    if len(tokens) < 2:
        return None
    spec = schema["instructions"].get(tokens[0])
    if spec is None:
        return None
    if len(tokens) == 2:
        enum_values = {value for values in schema["enums"].values() for value in values}
        if tokens[1] in enum_values:
            return None
    return f"行内不得出现完整可执行语句：`{span}`"


def instruction_doc_issues(text: str, schema: dict, source: str) -> list[Issue]:
    issues: list[Issue] = []
    lines = text.splitlines()

    title = next((line for line in lines if line.startswith("# ")), "")
    if not TITLE_PATTERN.fullmatch(title):
        issues.append(Issue(source, 1, "标题必须写成 `# NN - opcode（中文名）`"))

    headings = [(number, line[3:].strip()) for number, line in enumerate(lines, 1) if line.startswith("## ")]
    names = [name for _, name in headings]
    for number, name in headings:
        if name in BANNED_SECTIONS:
            issues.append(Issue(source, number, f"禁止的章节名：{name}"))
    positions = []
    for name in REQUIRED_SECTIONS:
        if name not in names:
            issues.append(Issue(source, 1, f"缺少必备章节：{name}"))
        else:
            positions.append(names.index(name))
    if len(positions) == len(REQUIRED_SECTIONS) and positions != sorted(positions):
        issues.append(Issue(source, 1, f"章节顺序必须是 {' → '.join(REQUIRED_SECTIONS)}"))
    if names and names[-1] != "必要注意事项":
        issues.append(Issue(source, 1, "必要注意事项必须是最后一节"))

    fences = [(number, line.strip()) for number, line in enumerate(lines, 1) if line.strip().startswith("```")]
    if len(fences) != 2:
        issues.append(Issue(source, 1, f"全文只能有一个代码块（导出格式），实际 {len(fences) // 2} 个"))
    else:
        (open_line, open_fence), (close_line, _) = fences
        if open_fence != "```text":
            issues.append(Issue(source, open_line, "导出格式代码块必须用 ```text 围栏"))
        if "导出格式" in names:
            section_line = headings[names.index("导出格式")][0]
            if not section_line < open_line:
                issues.append(Issue(source, open_line, "代码块必须位于导出格式章节下"))
        signature = [line for line in lines[open_line:close_line - 1] if line.strip()]
        if len(signature) != 1:
            issues.append(Issue(source, open_line, "导出格式只能写一行签名"))
        else:
            tokens = signature[0].split()
            spec = schema["instructions"].get(tokens[0])
            if spec is None:
                issues.append(Issue(source, open_line + 1, f"未知指令：{tokens[0]}"))
            elif len(tokens) != len(spec["tokens"]) + 1:
                issues.append(Issue(source, open_line + 1, f"签名应有 {len(spec['tokens']) + 1} 个 token，实际 {len(tokens)}"))
            stated = TOKEN_LINE_PATTERN.search(text)
            if not stated:
                issues.append(Issue(source, close_line, "导出格式后必须写明 token 数"))
            elif int(stated.group(1)) != len(tokens):
                issues.append(Issue(source, close_line, f"token 数应为 {len(tokens)}，实际写 {stated.group(1)}"))

    inside = False
    for number, line in enumerate(lines, 1):
        if line.strip().startswith("```"):
            inside = not inside
            continue
        if inside:
            continue
        if LINK_PATTERN.search(line):
            issues.append(Issue(source, number, "指令文档必须自包含，不得链接其他文档或代码文件"))
        if DOC_REF_PATTERN.search(line):
            issues.append(Issue(source, number, "指令文档必须自包含，不得指向其他文档（.md/.mlog、详见、参见）"))
        for span in INLINE_PATTERN.findall(line):
            message = inline_statement_issue(span, schema)
            if message:
                issues.append(Issue(source, number, message))
    return issues


def collect_files(paths: list[Path]) -> list[Path]:
    files = []
    for path in paths:
        if path.is_dir():
            files.extend(item for item in path.rglob("*") if item.suffix.lower() in (".md", ".mlog"))
        elif path.is_file():
            files.append(path)
    return sorted(set(files))


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint Mindustry Logic text and Markdown examples.")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--schema", type=Path, default=Path("schema/v160.5.json"))
    args = parser.parse_args()
    schema = json.loads(args.schema.read_text(encoding="utf-8"))
    files = collect_files(args.paths)
    issues = [issue for path in files for issue in lint_file(path, schema)]
    for issue in issues[:300]:
        print(issue)
    if len(issues) > 300:
        print(f"... {len(issues) - 300} more issues")
    print(f"{'FAIL' if issues else 'OK'} files={len(files)} issues={len(issues)}")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
