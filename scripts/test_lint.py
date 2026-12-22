import json
import unittest
from pathlib import Path

from lint_mlog import instruction_doc_issues, lint_code, markdown_blocks


ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "schema" / "v160.5.json").read_text(encoding="utf-8"))


def messages(code: str) -> list[str]:
    return [issue.message for issue in lint_code(code, SCHEMA)]


class LintTests(unittest.TestCase):
    def test_valid_program(self):
        code = """set ownerId 42
jump writeTag strictEqual flagVal 0
end
writeTag:
    ucontrol flag ownerId 0 0 0 0
    end
"""
        self.assertEqual(messages(code), [])

    def test_numeric_jump(self):
        self.assertIn("禁止数值 jump，改用标签", messages("jump 4 always x false\nend"))

    def test_invalid_block_flag(self):
        code = "ulocate ore 0 true @copper outX outY found build"
        self.assertTrue(any("非法 BlockFlag" in message for message in messages(code)))

    def test_sensor_token_count(self):
        self.assertTrue(any("sensor 应有 4 个 token" in message for message in messages("sensor currentRate @ipt")))

    def test_packcolor_token_count(self):
        self.assertTrue(any("packcolor 应有 6 个 token" in message for message in messages("packcolor color 1 0 0 1 0 0")))

    def test_undefined_label(self):
        self.assertIn("未定义标签：missing", messages("jump missing always x false\nend"))

    def test_bare_label(self):
        self.assertTrue(any("标签踩空" in message for message in messages("end\nfinish:")))

    def test_indent(self):
        result = messages("bad_label:\nucontrol flag core_id 0 0 0 0\n    set 中文 1\n")
        self.assertTrue(any("缩进 4 个空格" in message for message in result))

    def test_identifier_naming_is_not_gated(self):
        for code in ("set unit_count 1\nend", "set _tempResult 1\nend", "set 中文 1\nend", "set 单位 1\nend"):
            self.assertEqual(messages(code), [], code)

    def test_label_naming_is_not_gated(self):
        self.assertEqual(messages("中文标签:\n    end\n"), [])

    def test_no_argument_instructions(self):
        self.assertEqual(messages("noop\nwait 0\nstop\nend"), [])

    def test_uradar_retains_export_placeholder(self):
        self.assertEqual(messages("uradar enemy any any distance 0 1 target"), [])

    def test_complete_operation_enum(self):
        self.assertIn("shl", SCHEMA["enums"]["LogicOp"])
        self.assertIn("sign", SCHEMA["enums"]["LogicOp"])
        self.assertNotIn("this", SCHEMA["enums"]["LogicOp"])

    def test_schema_enums_are_not_empty(self):
        self.assertEqual([name for name, values in SCHEMA["enums"].items() if not values], [])

    def test_invalid_graphics_type(self):
        self.assertIn("非法 GraphicsType：definitelyInvalid", messages("draw definitelyInvalid 0 0 0 0 0 0"))

    def test_invalid_lookup_type(self):
        self.assertIn("非法 LookupContentType：definitelyInvalid", messages("lookup definitelyInvalid result 0"))
        self.assertIn("非法 LookupContentType：status", messages("lookup status result 0"))

    def test_invalid_query_shape(self):
        self.assertIn("非法 QueryShape：definitelyInvalid", messages("query definitelyInvalid unit @sharded 0 0 1 1"))

    def test_signature_code_block_is_not_executable(self):
        text = "```text\nsensor <result> <from> <type>\n```"
        self.assertEqual(markdown_blocks(text, SCHEMA, "doc.md"), [])

    def test_boolean_field_is_a_serialized_token(self):
        status = [token["name"] for token in SCHEMA["instructions"]["status"]["tokens"]]
        sound = [token["name"] for token in SCHEMA["instructions"]["playsound"]["tokens"]]
        self.assertEqual(status, ["clear", "effect", "unit", "duration"])
        self.assertEqual(sound[0], "positional")

    def test_valid_boolean_tokens(self):
        self.assertEqual(messages("status false @status-burning unit 10"), [])
        self.assertEqual(messages("playsound true @sfx-shoot 1 1 0 10 10 true"), [])

    def test_numeric_boolean_token_rejected(self):
        self.assertIn("positional 必须是字面量 true/false：1", messages("playsound 1 @sfx-shoot 1 1 0 10 10 true"))
        self.assertIn("clear 必须是字面量 true/false：apply", messages("status apply @status-burning unit 10"))

    def test_legacy_three_token_status_rejected(self):
        self.assertIn("status 应有 5 个 token，实际 4", messages("status @status-burning unit 10"))


VALID_DOC = """---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 01 - set（变量赋值）

## 导出格式

```text
set <result> <value>
```

共 3 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| result | 目标变量 |

## 行为

- 把源值复制到目标变量。

## 必要注意事项

- 对象赋值复制的是引用。
"""


def doc_messages(text: str) -> list[str]:
    return [issue.message for issue in instruction_doc_issues(text, SCHEMA, "doc.md")]


class InstructionDocTests(unittest.TestCase):
    def test_valid_doc(self):
        self.assertEqual(doc_messages(VALID_DOC), [])

    def test_extra_example_block_rejected(self):
        text = VALID_DOC.replace(
            "## 必要注意事项",
            "## 示例\n\n```text\nset retryCount 3\n```\n\n## 必要注意事项",
        )
        result = doc_messages(text)
        self.assertIn("禁止的章节名：示例", result)
        self.assertTrue(any("只能有一个代码块" in message for message in result))

    def test_legacy_section_names_rejected(self):
        for name in ("文本格式", "作用", "源码依据", "注意"):
            text = VALID_DOC.replace("## 行为", f"## {name}")
            self.assertIn(f"禁止的章节名：{name}", doc_messages(text))

    def test_missing_required_section(self):
        text = VALID_DOC.replace("## 行为\n\n- 把源值复制到目标变量。\n\n", "")
        self.assertIn("缺少必备章节：行为", doc_messages(text))

    def test_notes_must_be_last(self):
        text = VALID_DOC + "\n## 补充说明\n\n- 额外内容。\n"
        self.assertIn("必要注意事项必须是最后一节", doc_messages(text))

    def test_section_order(self):
        text = VALID_DOC.replace("## 参数", "## 行为").replace("## 行为\n\n- 把源值复制到目标变量。", "## 参数")
        self.assertTrue(any("章节顺序" in message for message in doc_messages(text)))

    def test_token_count_line_required(self):
        text = VALID_DOC.replace("共 3 个 token。\n\n", "")
        self.assertIn("导出格式后必须写明 token 数", doc_messages(text))

    def test_token_count_line_must_match(self):
        text = VALID_DOC.replace("共 3 个 token。", "共 2 个 token。")
        self.assertIn("token 数应为 3，实际写 2", doc_messages(text))

    def test_signature_must_match_schema(self):
        text = VALID_DOC.replace("set <result> <value>", "set <result>").replace("共 3 个 token。", "共 2 个 token。")
        self.assertIn("签名应有 3 个 token，实际 2", doc_messages(text))

    def test_fence_language(self):
        text = VALID_DOC.replace("```text", "```txt")
        self.assertIn("导出格式代码块必须用 ```text 围栏", doc_messages(text))

    def test_title_format(self):
        text = VALID_DOC.replace("# 01 - set（变量赋值）", "# set 变量赋值")
        self.assertIn("标题必须写成 `# NN - opcode（中文名）`", doc_messages(text))

    def test_inline_executable_statement_rejected(self):
        for span in ("set savedUnit @unit", "sensor result @unit @flag", "wait 0", "sync 123", "ubind selectedUnit"):
            text = VALID_DOC.replace("- 对象赋值复制的是引用。", f"- 例如 `{span}`。")
            self.assertTrue(
                any("行内不得出现完整可执行语句" in message for message in doc_messages(text)),
                span,
            )

    def test_inline_names_and_formulas_allowed(self):
        for span in ("ucontrol flag", "draw col", "cutscene stop", "op add", "radius * 8 - 7", "control = false", "p1 p2 p3 p4"):
            text = VALID_DOC.replace("- 对象赋值复制的是引用。", f"- 例如 `{span}`。")
            self.assertEqual(doc_messages(text), [], span)

    def test_signature_block_is_not_inline_violation(self):
        text = VALID_DOC.replace("set <result> <value>", "ucontrol flag value 0 0 0 0").replace("共 3 个 token。", "共 7 个 token。")
        text = text.replace("# 01 - set（变量赋值）", "# 17 - ucontrol flag（设置单位标记）")
        self.assertEqual(doc_messages(text), [])

    def test_cross_doc_link_rejected(self):
        text = VALID_DOC.replace(
            "- 对象赋值复制的是引用。",
            "- 完整用法见 [参考实现.mlog](参考实现.mlog)。",
        )
        self.assertIn("指令文档必须自包含，不得链接其他文档或代码文件", doc_messages(text))

    def test_cross_doc_reference_rejected(self):
        for phrase in ("详见编写与验证规范第 3 节。", "参见 03_radar.md。", "另见 `02_wait.md`。"):
            text = VALID_DOC.replace("- 对象赋值复制的是引用。", f"- {phrase}")
            self.assertTrue(
                any("不得指向其他文档" in message for message in doc_messages(text)),
                phrase,
            )


if __name__ == "__main__":
    unittest.main()
