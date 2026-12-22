---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 23 - ucontrol unbind（解除 LogicAI 控制）

## 导出格式

```text
ucontrol unbind 0 0 0 0 0
```

共 7 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| p1～p5 | 未使用，填 `0` |

## 行为

- 如果 `@unit` 当前控制器是 LogicAI，调用 `resetController()`，重建单位类型默认控制器。
- 单位随后按自身默认 AI 或指挥机制运行，不再沿用旧 LogicAI 的移动、瞄准和控制计时状态。
- **不会清除 `@unit` 变量**；它仍保存同一个单位对象引用，之后仍可重新执行控制指令。

## 必要注意事项

- **`unbind` 在源码中使用 `control = false`**：不会先把普通 AI 或玩家单位接管成 LogicAI 再解除。只有当前已经是 LogicAI 时才执行重置。
- 它解除的是控制器，不是单位绑定，也不是清空单位状态。`flag`、携带物品和载荷不会因该指令被清除；采矿目标和建造队列之后如何处理由新控制器及各子系统决定。
- 多个处理器共享一个单位时，`unbind` 会终止该单位当前 LogicAI，可能打断另一个处理器的控制，应避免争抢同一单位。
- 普通处理器仍受 `logicUnitControl` 总规则限制。需要重新控制时无需更换 `@unit`，执行可接管单位的控制指令即可。
