---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 25 - ulocate（单位定位）

## 导出格式

```text
ulocate <locate> <flag> <enemy> <ore> <outX> <outY> <outFound> <outBuild>
```

共 9 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| locate | 定位模式：`building`、`ore`、`spawn`、`damaged` |
| flag | `BlockFlag` 建筑分类；只在 building 模式参与搜索，但所有模式都必须填写有效枚举值 |
| enemy | building 模式：假（`0`、约 `0` 或 `null`）搜索同队建筑，真（数值绝对值 ≥ 0.00001，通常写 `1`；对象非 `null`）搜索其他队伍建筑；其他模式忽略 |
| ore | ore 模式要查找的物品内容，如 `@copper`；其他模式忽略 |
| outX、outY | 输出目标的 tile 坐标 |
| outFound | 找到目标为 `1`，否则为 `0` |
| outBuild | 输出建筑引用；新搜索结果不满足条件时本次写 `null`，缓存命中时无条件写回缓存值（可能是旧引用） |

> 导出时始终保留全部 9 个 token。即使使用 ore、spawn 或 damaged，`flag` 也不能填 `0`；可固定使用 `core` 作为占位。编辑器提供的建筑分类为 `core`、`storage`、`generator`、`turret`、`factory`、`repair`、`battery`、`reactor`、`drill`、`shield`。

## 行为

| 模式 | 搜索行为 |
|---|---|
| building | 从建筑索引中找最近的指定分类建筑；enemy 决定同队或其他队伍 |
| ore | 按 20×20 象限抽样（每象限取首个登记矿格）选最近候选，不保证严格最近；不搜索墙矿 |
| spawn | 查找最近的当前地图出生点 |
| damaged | 查找最近的同队受损建筑 |

- 搜索本身通常不受单位武器范围限制，输出坐标由世界坐标除以 `8` 转回 tile 坐标；多格建筑使用其实体中心，因此可能出现半格坐标。
- `outBuild` 有额外限制：本次重新搜索时，只有目标建筑存在，并且它与处理器同队或单位处于 `max(unit.range(), 220)` 世界单位内（其中 `220` 世界单位等于 `27.5` 格），才写入缓存并输出引用；否则本次输出 `null`，但不会清除缓存里的旧建筑引用。
- 同一条 ulocate 指令在同一单位 LogicAI 上使用约 40 tick 的结果缓存；缓存命中时不会重新搜索，而是无条件写回缓存中的坐标、found 与建筑引用（`outBuild` 写回 `cache.build`），这些值可能来自更早的搜索。

## 必要注意事项

- **使用结果前必须校验 `outFound` 与 `outBuild`**。搜索失败或当前绑定不可用时，源码不会清空缓存里的旧坐标与旧建筑引用；缓存命中时还会无条件写回缓存建筑引用，因此即使 `outFound` 为 `0` 或目标已在范围外，`outBuild` 也可能非 `null` 且指向更早的建筑。使用前应确认 `outFound` 为真、引用非 `null` 且 `isValid`、队伍符合预期，并重新检查距离。
- 缓存属于具体指令实例和单位 LogicAI，不是按所有搜索参数实时失效。修改运行时变量不会强制同一条指令立即重新定位。
- ore 找到的只是位置，不保证当前单位能采该矿，也不会自动移动；应再用 `pathfind` 接近并执行 `mine`。
- 会创建或复用 LogicAI，并刷新约 10 秒控制计时器；普通处理器仍受 `logicUnitControl`、队伍和控制器可接管性限制，玩家正在控制的单位不能作为定位来源。
