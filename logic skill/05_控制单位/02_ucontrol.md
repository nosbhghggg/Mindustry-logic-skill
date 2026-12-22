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
| `stop` | 停止移动，并清除采矿目标与建造队列 | p1、p2 |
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
| `unbind` | 解除 LogicAI 控制 | 无 |

## 行为

- 统一前置检查：非特权处理器要求地图规则 `logicUnitControl` 开启；单位必须有效、属于本队（特权处理器可跨队）、`isLogicControllable()` 为真，并且就是当前 `@unit`。
- 通过检查后，单位若不在 LogicAI 控制下会新建 LogicAI 接管，并清空原采矿目标与建造队列；已在 LogicAI 控制下则只把控制器指向本处理器。
- 每次成功控制都把控制计时器刷新为 `LogicAI.logicControlTimeout`（约 10 秒）。
- 坐标参数按 tile 传入，内部换算为世界坐标；随后按 type 分派到移动、瞄准、采矿、建造、搬运等子系统。
- `unbind` 与 `within` 不建立控制：前者只把 LogicAI 恢复为默认控制器，后者只做检测并写入结果。

## 必要注意事项

- 各子模式的槽位语义与副作用不同，以对应子模式篇为准；上面的总表只列「用到的槽」，不代表槽位含义相同。
- `within` 的 p4、`getBlock` 的 p3～p5 是输出变量；传占位变量不会报错，但读不到结果。
- `build` 与 `deconstruct` 还分别受地图规则 `logicUnitBuild`、`logicUnitDeconstruct` 限制。
- 玩家正在控制的单位 `isLogicControllable()` 为假，无法被接管；`logicUnitControl` 关闭时非特权处理器的整条指令直接返回。
- 世界处理器等特权处理器可跨队伍控制，并绕过 `logicUnitControl` 等规则限制。
- 从其他 AI 接管时清空采矿目标与建造队列只发生在接管那一刻；之后单独执行 `idle` 不会再清空。
