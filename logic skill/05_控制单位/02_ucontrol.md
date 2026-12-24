---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 02 - ucontrol（单位控制）

## 导出格式

```text
ucontrol <type> <p1> <p2> <p3> <p4> <p5>
```

共 7 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| type | 子模式，取 `LUnitControl` 的 21 个枚举值之一 |
| p1～p5 | 含义随 type 变化；未使用的槽填 `0` |

### 子模式

| 子模式 | 作用 | 用到的槽 |
|---|---|---|
| `idle` | 停止逻辑移动 | 无 |
| `stop` | 停止逻辑移动，并清除采矿目标与建造队列 | 无 |
| `move` | 直线移动到坐标 | p1、p2 |
| `approach` | 接近目标点并保持半径 | p1～p3 |
| `pathfind` | 寻路到坐标 | p1、p2 |
| `autoPathfind` | 自动进攻寻路 | 无 |
| `boost` | 开关助推 | p1 |
| `target` | 瞄准坐标 | p1～p3 |
| `targetp` | 瞄准对象 | p1、p2 |
| `itemDrop` | 向建筑存入物品，或清空携带 | p1、p2 |
| `itemTake` | 从建筑取物品 | p1～p3 |
| `payDrop` | 放下载荷 | 无 |
| `payTake` | 拾取载荷 | p1 |
| `payEnter` | 作为载荷进入建筑 | 无 |
| `mine` | 设置采矿目标 | p1、p2 |
| `flag` | 设置单位 `flag` 字段 | p1 |
| `build` | 设置建造计划 | p1～p5 |
| `deconstruct` | 设置拆除计划 | p1、p2 |
| `getBlock` | 读取格子与建筑，结果写入 p3～p5 | p1、p2 |
| `within` | 单位到点范围检测，结果写入 p4 | p1～p3 |
| `unbind` | 解除 LogicAI 控制（非 LogicAI 无操作） | 无 |

## 行为

- 公共规则门禁：整条指令先检查地图规则 `logicUnitControl`，非特权处理器在规则关闭时直接返回，不做输出也不建立控制；特权处理器绕过。
- 控制类子模式（除 `within` 与 `unbind` 外的 19 个子模式）还要求 `@unit` 是有效单位、属于本队（特权处理器可跨队）、就是当前绑定对象，且控制器 `isLogicControllable()` 为真；不满足时直接跳过。
- 控制类检查通过后，单位若不在 LogicAI 控制下，会新建 LogicAI 接管，并清空原采矿目标与建造队列；已在 LogicAI 控制下则只把控制器指向本处理器。随后把控制计时器刷新为 `LogicAI.logicControlTimeout`（约 10 秒）。
- 坐标参数按 tile 传入，内部换算为世界坐标；随后按 type 分派到移动、瞄准、采矿、建造、搬运等子系统。
- `within` 与 `unbind` 不适用控制类接管检查：`within` 只要求规则门禁通过且 `@unit` 是 `Unit`，玩家控制的单位也能测距并把 `1` 或 `0` 写入 p4；若单位已有 LogicAI 且通过 `checkLogicAI` 的有效性、队伍与可接管检查，还会把它的控制器改指当前处理器并刷新控制计时器，可能影响原控制者的 `@controller == @this` 复检。`unbind` 仅当 `@unit` 当前控制器是 LogicAI 时调用 `resetController()`，否则无操作。

## 必要注意事项

- 各子模式的槽位语义与副作用不同，以对应子模式篇为准；上面的总表只列「用到的槽」，不代表槽位含义相同。
- `within` 的 p4、`getBlock` 的 p3～p5 是输出变量；传占位变量不会报错，但读不到结果。
- `build` 与 `deconstruct` 还分别受地图规则 `logicUnitBuild`、`logicUnitDeconstruct` 限制。
- 玩家正在控制的单位 `isLogicControllable()` 为假，无法被接管；`logicUnitControl` 关闭时非特权处理器的整条指令直接返回。
- 世界处理器等特权处理器可跨队伍控制，并绕过 `logicUnitControl` 等规则限制。
- 从其他 AI 接管时清空采矿目标与建造队列只发生在接管那一刻；之后单独执行 `idle` 不会再清空。
