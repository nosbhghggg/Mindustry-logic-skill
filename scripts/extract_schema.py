from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def split_args(text: str) -> list[str]:
    result, start, depth = [], 0, 0
    quoted = False
    escaped = False
    for i, char in enumerate(text):
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
            continue
        if char == '"':
            quoted = True
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        elif char == "," and depth == 0:
            result.append(text[start:i].strip())
            start = i + 1
    result.append(text[start:].strip())
    return [part for part in result if part]


def strip_line_comments(text: str) -> str:
    result = []
    quoted = False
    escaped = False
    i = 0
    while i < len(text):
        char = text[i]
        if quoted:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
            i += 1
        elif char == '"':
            quoted = True
            result.append(char)
            i += 1
        elif char == "/" and i + 1 < len(text) and text[i + 1] == "/":
            while i < len(text) and text[i] != "\n":
                i += 1
        else:
            result.append(char)
            i += 1
    return "".join(result)


def enum_values(path: Path, name: str) -> list[str]:
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"/\*[\s\S]*?\*/", "", text)
    text = strip_line_comments(text)
    match = re.search(rf"\benum\s+{re.escape(name)}(?:\s+implements\s+[^\{{]+)?\s*\{{", text)
    if not match:
        return []

    start = match.end()
    depth = 1
    quoted = False
    escaped = False
    end = -1
    for index in range(start, len(text)):
        char = text[index]
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
            continue
        if char == '"':
            quoted = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                end = index
                break
        elif char == ";" and depth == 1:
            end = index
            break
    if end < 0:
        return []

    values = []
    for part in split_args(text[start:end]):
        found = re.search(r"\b([A-Za-z_]\w*)\b", part)
        if found:
            values.append(found.group(1))
    return values


FIELD_PATTERN = re.compile(
    r"^[ \t]*public[ \t]+((?:(?:transient|static|final)[ \t]+)*)"
    r"([A-Za-z_]\w*)(?:<[^\n]*>)?(?:\[\])?[ \t]+([^;{}]+);",
    re.M,
)
NAME_PATTERN = re.compile(r"([A-Za-z_]\w*)(?:[ \t]*=.*)?")


def statement_fields(body: str) -> list[dict]:
    """Tokens in the order LogicStatementProcessor writes them: every
    non-transient, non-static public field, in declaration order."""
    tokens = []
    for modifiers, java_type, declaration in FIELD_PATTERN.findall(body):
        if re.search(r"\b(?:transient|static)\b", modifiers):
            continue
        for item in split_args(declaration):
            match = NAME_PATTERN.fullmatch(item.strip())
            if not match:
                continue
            name = match.group(1)
            if java_type == "String":
                tokens.append({"name": name, "kind": "value"})
            elif java_type == "boolean":
                # Boolean.valueOf(token): only the literal "true" is true.
                tokens.append({"name": name, "kind": "bool"})
            elif java_type in ("int", "float", "long", "double", "short", "byte"):
                tokens.append({"name": name, "kind": "value"})
            else:
                tokens.append({"name": name, "kind": "enum", "enum": java_type})
    return tokens


def extract(source: Path, version: str) -> dict:
    logic_dir = source / "core" / "src" / "mindustry" / "logic"
    statements_path = logic_dir / "LStatements.java"
    text = statements_path.read_text(encoding="utf-8")
    registrations = list(re.finditer(r'@RegisterStatement\("([^"]+)"\)\s+public static class\s+(\w+)', text))
    instructions = {}
    unsupported = []
    enum_paths = {}

    def get_enum(name: str) -> list[str]:
        if name == "LookupContentType":
            global_vars = (logic_dir / "GlobalVars.java").read_text(encoding="utf-8")
            match = re.search(r"lookableContent\s*=\s*\{([^}]*)\}", global_vars)
            return re.findall(r"ContentType\.(\w+)", match.group(1)) if match else []
        if name not in enum_paths:
            direct = logic_dir / f"{name}.java"
            matches = list((source / "core" / "src").rglob(f"{name}.java"))
            if direct.exists():
                enum_paths[name] = direct
            elif matches:
                enum_paths[name] = matches[0]
            else:
                nested = re.compile(rf"\benum\s+{re.escape(name)}\b")
                enum_paths[name] = next(
                    (
                        candidate
                        for candidate in (source / "core" / "src").rglob("*.java")
                        if nested.search(candidate.read_text(encoding="utf-8"))
                    ),
                    direct,
                )
        return enum_values(enum_paths[name], name)

    bodies = {}
    for index, registration in enumerate(registrations):
        end = registrations[index + 1].start() if index + 1 < len(registrations) else len(text)
        bodies[registration.group(2)] = text[registration.end():end]

    for name, class_name in (registration.groups() for registration in registrations):
        if name.startswith("#"):
            continue
        body = bodies[class_name]
        if name == "jump":
            instructions[name] = {
                "class": class_name,
                "tokens": [
                    {"name": "dest", "kind": "label"},
                    {"name": "op", "kind": "enum", "enum": "ConditionOp"},
                    {"name": "value", "kind": "value"},
                    {"name": "compare", "kind": "value"},
                ],
            }
            continue
        tokens = statement_fields(body)
        if name == "lookup":
            tokens[0]["enum"] = "LookupContentType"
        parent = re.match(r"\s*extends\s+([A-Za-z_]\w*)", body)
        if parent and parent.group(1) in bodies:
            tokens.extend(statement_fields(bodies[parent.group(1)]))
        if not re.search(r"public\s+LInstruction\s+build\s*\(\s*LAssembler\s+\w+\s*\)", body):
            unsupported.append(name)
            continue
        instructions[name] = {"class": class_name, "tokens": tokens}

    used_enums = sorted({token["enum"] for item in instructions.values() for token in item["tokens"] if token["kind"] == "enum"})
    enums = {name: get_enum(name) for name in used_enums}
    empty = [name for name, values in enums.items() if not values]
    if empty:
        raise ValueError(f"Failed to extract enums: {', '.join(empty)}")
    return {
        "version": version,
        "source": "core/src/mindustry/logic/LStatements.java",
        "instructions": dict(sorted(instructions.items())),
        "enums": enums,
        "unsupported": sorted(unsupported),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a Logic signature schema from Mindustry sources.")
    parser.add_argument("--source", type=Path, required=True, help="Mindustry source root")
    parser.add_argument("--version", default="160.5")
    parser.add_argument("--output", type=Path, default=Path("schema/v160.5.json"))
    parser.add_argument("--check", action="store_true", help="Compare without writing")
    args = parser.parse_args()
    data = extract(args.source, args.version)
    generated = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text(encoding="utf-8") != generated:
            print(f"OUTDATED {args.output}")
            return 1
        print(f"OK {args.output}")
        return 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(generated, encoding="utf-8")
    print(f"OK {args.output} instructions={len(data['instructions'])} enums={len(data['enums'])} unsupported={len(data['unsupported'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
