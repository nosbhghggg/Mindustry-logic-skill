---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 04 - spawn（生成单位）

## 导出格式

```text
spawn <type> <x> <y> <rotation> <team> <result> <effect>
```

共 8 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| type | 单位类型对象引用，如 `@dagger` |
| x、y | 生成位置的 tile 坐标，经 `World.unconv()` 转为世界坐标，再叠加 ±0.01 世界单位（约 ±0.00125 格）的随机偏移防止重叠 |
| rotation | 出生朝向，单位是度 |
| team | 队伍对象（`@sharded` 等）或队伍序号 |
| result | 接收生成出的单位对象的变量 |
| effect | 布尔表达式（按 `LVar.bool()` 求值，阈值 0.00001）：`true`/`false`、`1`/`0` 或变量均可；控制是否播放出生特效 |

## 行为

- 只有在 `team` 解析成功、`type` 是 `UnitType`、该类型不是 `internal`、且 `Units.canCreate(team, type)` 通过时才真正生成；`Units.canCreate` 会检查人口上限，并拒绝 `isBanned`（受白名单/封禁规则影响）的单位。
- 生成走 `type.spawn()`；`effect` 为真调用 `spawner.spawnEffect()`：附加 `unmoving` 30 tick 与 `invincible` 60 tick，调用 `unit.unloaded()`、触发 `UnitSpawnEvent`，并通过 `Call.spawnEffect` 同步出生光效（`Fx.unitSpawn`，30 tick 后 `Fx.spawn`）；`effect` 为假只调用 `unit.unloaded()` 并触发 `UnitSpawnEvent`，不附状态也不播光效，但仍算正常生成。
- 成功时把单位对象写入 `result`，之后可以直接交给 `ucontrol`（先用 `ubind`）或 `sensor`。

## 必要注意事项

- 条件不满足时是**静默跳过**，`result` 保持执行前的旧值，不会被清成 `null`。要判断是否生成成功，先把 `result` 置 `null` 再检测。
- `x`/`y` 是 tile 坐标，不是像素坐标；填 `400 400` 会落在地图第 400 格处。
- 指令开头是 `if(net.client()) return;`，只在服务器生成；客户端本地执行时被跳过，玩家看到的新单位来自实体同步。
- 人口上限由 `Units.canCreate()` 判定，超限后 `spawn` 会持续静默失败；`unitCap` 规则可用 `setrule` 调整。`useUnitCap=false` 的单位直接通过，绕过上限与禁令；非 PvP 波次队伍、战役波次队伍、`disableUnitCap` 或 `team.ignoreUnitCap` 为真时上限按 `Integer.MAX_VALUE` 处理，不受 `unitCap` 限制。
- 世界处理器在每台机器本地执行，但本指令开头的 `net.client()` 守卫保证只有服务器真正生成，不会出现各客户端各造一个单位（这一点与 `bullet` 不同）。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
