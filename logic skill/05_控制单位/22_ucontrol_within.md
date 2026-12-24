---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 22 - ucontrol within（单位到点范围检测）

## 导出格式

```text
ucontrol within x y radius result 0
```

共 7 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| x、y | 目标点的 tile 坐标 |
| radius | 检测半径，单位为 tile |
| result | 输出变量：单位到目标点距离在半径内为 `1`，否则为 `0` |
| p5 | 未使用，填 `0` |

## 行为

- 将目标坐标和半径乘以 `8` 转为世界单位，调用当前 `@unit` 的 `within` 距离检查，并立即输出 `1` 或 `0`。
- 检测的是单位位置到一个目标点的距离，不是与某栋建筑的交互范围，也不会考虑建筑体积。
- 无缓存，每次执行都根据当前位置重新计算。

## 必要注意事项

- **`within` 在源码中使用 `control = false`**：不会为了测距把普通 AI 或玩家控制器替换成 LogicAI，玩家控制或普通 AI 单位也能测距并写入 p4。
- 若单位本来已由有效 LogicAI 控制且通过 `checkLogicAI` 的有效性、队伍与可接管检查，`checkLogicAI` 会把它的控制器改指当前处理器并刷新约 10 秒控制计时器；另一处理器只做一次测距，就可能让原控制者按 `@controller == @this` 的复检失败。它不是保证“任何情况下都不改写控制者或不刷新计时”的指令。
- 普通处理器仍受 `logicUnitControl` 总规则限制。`@unit` 不是单位对象时不会执行测距，也不会改写 p4。
- 到达检测只是采样结果，不包含减速或刹车；单位可能因惯性越过目标点。
