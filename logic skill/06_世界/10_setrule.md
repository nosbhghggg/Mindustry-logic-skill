---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 10 - setrule（修改关卡规则）

## 导出格式

```text
setrule <rule> <value> <p1> <p2> <p3> <p4>
```

共 7 个 token。绝大多数规则只用 `value`，`p1`～`p4` 填 `0`；只有 `mapArea` 和队伍倍率类规则会用到参数位。

## 参数

| 参数 | 说明 |
|---|---|
| rule | `LogicRule` 枚举名，**大小写敏感**，写错整条变灰色积木后静默无效 |
| value | 主值，含义与单位随规则而变，见下表 |
| p1～p4 | 仅 `mapArea`（x/y/w/h）与队伍倍率（p1 = 队伍）使用 |

### 波次与状态类

| rule | value 含义 | 写入目标 |
|---|---|---|
| `wave` | 整数波次，最小被抬到 1 | `state.wave`（运行时状态，非配置） |
| `currentWaveTime` | 秒，内部乘 60 | `state.wavetime` |
| `waveSpacing` | 秒，内部乘 60 | `state.rules.waveSpacing` |
| `waveTimer` | 布尔 | `state.rules.waveTimer` |
| `waves` | 布尔 | `state.rules.waves` |
| `waveSending` | 布尔 | `state.rules.waveSending` |
| `attackMode` | 布尔 | `state.rules.attackMode` |

### 地图与表现类

| rule | value 含义 | 备注 |
|---|---|---|
| `unitCap` | 整数，最小 0 | 全局上限；`unitCapVariable` 不受本指令影响 |
| `enemyCoreBuildRadius` | **格**，内部乘 8 | |
| `dropZoneRadius` | **格**，内部乘 8 | |
| `lighting` / `unitLight` | 布尔 | |
| `ambientLight` | 打包颜色 | 用 `%rrggbb`、`%[名称]` 或 `packcolor` 的结果 |
| `solarMultiplier` / `dragMultiplier` | 浮点，最小 0 | |
| `canGameOver` / `pauseDisabled` | 布尔 | |
| `musicVolume` | 浮点，夹到 0～1 | |
| `mapArea` | **忽略 `value`**，改用 `p1`=x、`p2`=y、`p3`=宽、`p4`=高（tile 整数） | 坐标负数夹到 0，宽高夹到地图尺寸；覆盖整图时直接关闭限制 |

### 封禁与队伍倍率

| rule | 参数用法 | 备注 |
|---|---|---|
| `ban` / `unban` | `value` 必须是内容对象引用（`@router`、`@dagger`），`p1`～`p4` 忽略 | 只认 `Block` 与 `UnitType`，其他类型静默无效；封禁方块会重建建造栏 |
| `buildSpeed`、`unitHealth`、`unitBuildSpeed`、`unitMineSpeed`、`unitCost`、`unitDamage`、`blockHealth`、`blockDamage` | `value` = 倍率，**`p1` = 队伍**（`@sharded` 或队伍序号） | `p1` 解析不到队伍时整条静默无效。钳位：`buildSpeed` 0.001～50、`unitBuildSpeed` 0～50、`unitHealth` 与 `blockHealth` 最小 0.001，其余最小 0 |
| `rtsMinWeight`、`rtsMinSquad` | `value` = 数值，**`p1` = 队伍**（`@sharded` 或队伍序号） | `p1` 解析不到队伍时整条静默无效。没有最小 0 钳位，可为负；`rtsMinWeight` 直接写入，`rtsMinSquad` 用 `(int)` 向零截断取整，不是四舍五入 |

## 行为

- 直接改写 `state.rules`（少数写 `state`）的对应字段，没有 `net.client()` 或 `headless` 守卫，因此每台运行该处理器的机器各自修改本地规则副本。
- `mapArea` 是例外：它经由 `Call.setMapArea()`；该调用只在 `net.server() || !net.active()` 时本地执行，且只有 `net.server()` 才向客户端广播 `SetMapAreaCallPacket`。多人联机时客户端上的世界处理器执行这条分支是 no-op，不会向服务器发请求；只有服务器侧世界处理器执行才生效并广播，随后各端重新计算黑暗范围与限制区。

## 必要注意事项

- 规则改动不会自动发给客户端。`state.rules` 只有在服务器主动下发规则包（例如玩家加入、`Call.setRules`）时才会同步，届时会**覆盖**客户端上本地 `setrule` 改出来的值。想让全体玩家看到一致效果，应在服务器上的世界处理器执行，或避免依赖规则同步时机。
- 秒/ tick 陷阱：`waveSpacing` 和 `currentWaveTime` 传的是秒，内部乘 60；`state.wavetime` 本身按 tick 计。半径类传格，内部乘 8。
- `wave` 写 0 或负数会被抬成 1，无法用它把波次清零。
- 封禁方块与地图编辑器/规则里的 `blockWhitelist`、`unitWhitelist` 语义相互纠缠：白名单模式下“封禁”的实际表现是反向的，改动前先确认当前规则模式。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
