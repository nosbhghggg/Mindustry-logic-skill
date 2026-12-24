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
| effect | 状态效果常量，形如 `@status-burning`；mlog 文本里的裸效果名（如 `burning`）仍会被 `LParser` 自动补成 `@status-burning`，推荐显式写 `@status-xxx`；拼错才解析成 null 静默失效 |
| unit | 目标单位变量，只接受单位对象 |
| duration | 秒数，运行时乘以 60 转成 tick；清除模式下被忽略，但仍要占位 |

## 行为

- 目标是 `Unit` 且效果是 `StatusEffect` 时才执行：清除走 `unit.unapply(effect)`，施加走 `unit.apply(effect, duration * 60)`。
- 已存在同一状态时，`applyStatus(effect, duration, false)` 把剩余时间设为 `Math.max(现有剩余, 新时长)`：重复施加只会延长到两者中较长者，不叠加，也不会缩短。
- 服务器独占：指令开头是 `if(net.client()) return;`，状态变化随后由单位实体同步给各客户端。

## 必要注意事项

- 第一位只认 `true`/`false` 两个字面量。文本读取用的是 `Boolean.valueOf`，写数字 `1` 会得到 `false`，于是本该清除的指令变成施加。
- 推荐显式写 `@status-xxx`。mlog 里的裸效果名（如 `burning`）在文本读取时仍会被 `LParser` 检查并补成 `@status-burning`，所以裸名不是必错；只有拼错或写成不存在的名字才会解析成 null，指令静默无效。
- 目标写建筑、写 `@unit` 但没有绑定单位、或效果名拼错，都是静默 no-op，没有返回位。
- 带 `permanent` 标志的状态在编辑界面里会隐藏 duration 输入框，但文本格式固定 5 个 token，duration 位仍要写出来（通常填 `0`）。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
