---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 06 - status（施加或清除状态效果）

## 导出格式

```text
status <clear> <effect> <unit> <duration>
```

共 5 个 token。第一位是布尔开关，不是 `apply`/`clear` 这样的模式词。

## 参数

| 参数 | 说明 |
|---|---|
| clear | 布尔字面量：`false` 施加，`true` 清除。写 `0`/`1` 无效，数字会被解析成 `false` |
| effect | 状态效果常量，形如 `@status-burning`；必须是带 `@status-` 前缀的完整常量 |
| unit | 目标单位变量，只接受单位对象 |
| duration | 秒数，运行时乘以 60 转成 tick；清除模式下被忽略，但仍要占位 |

## 行为

- 目标是 `Unit` 且效果是 `StatusEffect` 时才执行：清除走 `unit.unapply(effect)`，施加走 `unit.apply(effect, duration * 60)`。
- 施加会刷新该状态的剩余时长，不做叠加计时；重复施加同一个状态等于把计时器重新拨满。
- 服务器独占：指令开头是 `if(net.client()) return;`，状态变化随后由单位实体同步给各客户端。

## 必要注意事项

- 第一位只认 `true`/`false` 两个字面量。文本读取用的是 `Boolean.valueOf`，写数字 `1` 会得到 `false`，于是本该清除的指令变成施加。
- 状态名必须写完整的 `@status-xxx` 常量。裸名 `burning` 会被当成未定义变量解析成 null，指令静默无效。解析器里那段“裸名自动补 `@status-` 前缀”的兼容代码检查的是第 2 个 token，而现在的第 2 个 token 是布尔位，所以这条路已经走不通。
- 目标写建筑、写 `@unit` 但没有绑定单位、或效果名拼错，都是静默 no-op，没有返回位。
- 带 `permanent` 标志的状态在编辑界面里会隐藏 duration 输入框，但文本格式固定 5 个 token，duration 位仍要写出来（通常填 `0`）。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
