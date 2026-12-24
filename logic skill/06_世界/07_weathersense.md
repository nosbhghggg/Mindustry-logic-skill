---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 07 - weathersense（检测天气是否生效）

## 导出格式

```text
weathersense <to> <weather>
```

共 3 个 token。输出变量在前，天气常量在后，与编辑界面里 `to = weather @rain` 的排布一致。

## 参数

| 参数 | 说明 |
|---|---|
| to | 接收结果的变量，写入布尔值（`1` 或 `0`） |
| weather | 天气常量，如 `@rain`、`@snowing`、`@sandstorm`、`@sporestorm`、`@fog`、`@suspend-particles`；mod 天气同样可用。注意 `@snow` 是地板方块 Floor，不是天气 |

## 行为

- 当第二个参数解析为 `Weather` 对象，且该天气当前有活动实例时写 `1`，否则写 `0`。
- “活动”的判定是在天气实体组里查找该天气（`Weather.isActive()`），不是遍历 `state.rules.weather` 的配置表；配置里存在但此刻没生成的天气读到 `0`。
- 没有 `net.client()` 或 `headless` 守卫，各机器读本地状态；天气实体本身由服务器同步，所以结果通常一致。

## 必要注意事项

- 参数顺序写反（把天气放前面）时，第一个 token 仍是天气常量对象，对它 `setbool` 因常量保护被忽略；第二个（原结果变量）被当天气变量读取，通常为 null；原结果变量不写入、保持旧值（未赋值时才为 0），不是“两个变量结果恒为 0”。
- `weather` 不是 `Weather` 对象时同样写 `0`。天气常量注册名只有 `@名称` 一种形式，拼错不会得到提示。
- 需要主动开关天气请用 `weatherset`；用它把天气拉起后立刻 `weathersense` 可能读到 `0`，因为天气实体是经由网络调用在服务器侧创建后才出现在组里的。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
