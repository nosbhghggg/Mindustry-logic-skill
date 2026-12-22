---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 20 - ucontrol deconstruct（设置拆除计划）

## 导出格式

```text
ucontrol deconstruct x y 0 0 0
```

共 7 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| x、y | 拆除位置的 tile 坐标 |
| p3～p5 | 未使用，填 `0` |

## 行为

- 单位具备建造/拆除能力且规则允许时，在指定格子建立 `breaking = true` 的建造计划。
- 普通处理器需要地图规则允许逻辑单位拆除（`logicUnitDeconstruct`）；特权处理器可绕过该专项限制。
- 目标必须通过 `Build.validBreak`：格子存在、方块可破坏且队伍可交互；环境方块还受环境拆除规则影响。
- 每次有效执行都会清空旧建造队列，再添加当前拆除计划，由建造子系统在实际拆除范围内处理。

## 必要注意事项

- **`deconstruct` 不自动移动或寻路。** 单位必须先到达自身建造范围内，否则计划虽可存在，建造子系统不会执行拆除。
- 除专项 `logicUnitDeconstruct` 外，普通处理器仍受 `logicUnitControl` 总规则、队伍和控制器可接管性限制。
- 建造与拆除共用计划和队列机制；切换任务会清理旧队列，因此不要假设多次 `deconstruct` 会自然排成批量拆除队列。
- 会触发逻辑控制状态并刷新约 10 秒控制计时器。
