---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 18 - setprop（改写对象属性）

## 导出格式

```text
setprop <type> <of> <value>
```

共 4 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| type | 属性键：`LAccess` 常量（如 `@health`）或内容引用（物品、流体、状态效果名） |
| of | 目标对象，必须实现 `Settable`：建筑、单位、子弹 |
| value | 新值；对象值与数值值走不同分支 |

## 行为

- `value.isobj` 为真时调用 `setProp(LAccess, Object)`，否则调用 `setProp(LAccess, double)`；`type` 是内容引用（`UnlockableContent`）时走 `setProp(content, double)`。
- 目标不是 `Settable`，或 `type` 既不是 `LAccess` 也不是内容引用时，整条静默无效。
- 没有 `net.client()` 守卫，各端本地执行；实际能否被玩家看到取决于该属性是否随实体/建筑同步。

## 各目标可写的属性

### 建筑（`Building`）

| 键 | 说明 |
|---|---|
| `@health` | 夹到 `0..maxHealth`；写 0 会触发建筑摧毁流程 |
| `@team` | 换队伍（数值按队伍序号，对象按 `Team`） |
| `@totalPower` | 只对方块有缓冲电力（`consPower.buffered`）有效，写入的是**能量存量**，内部按容量归一化 |
| `@copper` 等物品名 | 增删容器内该物品数量（受 `acceptStack` 与容量限制） |
| `@water` 等流体名 | 设置该流体存量，减少总是允许，增加需符合当前容纳条件 |

### 单位（`Unit`）

| 键 | 说明 |
|---|---|
| `@health` | 夹到 `0..maxHealth`，写 0 直接 `kill()` |
| `@shield` | 最小 0 |
| `@x`、`@y` | **tile 坐标**，内部 `World.unconv()`；非本地单位会重算插值 |
| `@velocityX`、`@velocityY` | 单位是格/秒（内部乘 `tilesize/60` 换算为像素/tick） |
| `@speed` | 单位是格/秒，取 `clamp(value, 0, 1000)` 后通过动态状态设置 `speedMultiplier`，使 `sensor` 读 `@speed` 时得到目标值；不直接改 `vel`，改当前速度用 velocityX/velocityY，与子弹 `@speed` 口径不同 |
| `@rotation` | 度 |
| `@flag` | 单位的 `flag` 字段，与 `ucontrol flag` 是同一个值 |
| `@armor` | 最小 0 |
| `@team` | 换队伍；客户端上被忽略（`!net.client()`） |
| `@payloadType` | 只接受 `Block` 或 `UnitType` 对象来塞一个货载，`null` 弹出一个；仅服务器侧 |
| 物品名 | 同时设置单位的搬运物品与数量（数量夹到 `itemCapacity`） |
| 状态效果名（`@status-burning`） | 设置该状态的剩余时间，**单位是秒**（内部乘 60）；必须带 `@status-` 前缀，`@burning` 是未定义变量（null）会静默无效 |

### 子弹（`Bullet`）

| 键 | 说明 |
|---|---|
| `@health` | 写入的是子弹的 `damage` 字段 |
| `@x`、`@y` | tile 坐标 |
| `@velocityX`、`@velocityY` | 格/秒（内部乘 `tilesize/60` 写入 `vel`） |
| `@speed` | 直接 `vel.setLength(value * 8f)`，即**格/tick**（不是格/秒）；`sensor` 读 `@speed` 返回的是 `type.speed * 60 / tilesize`（子弹类型默认速度），不反映 `vel` 或本指令写入 |
| `@rotation` | 只写 `rotation` 字段，不改变 `vel`；移动中 `rotation()` 取速度方向，所以设置它不会改变弹道，改方向要写 `velocityX`/`velocityY` |
| `@team` | 队伍 |
| `@bulletLifetime`、`@bulletTime` | tick 为单位的寿命与已存活时间 |

## 必要注意事项

- 键名拼错或目标不支持该键都是**静默无效**，没有返回位。写完后用 `sensor` 读回确认，比事后 debug 省事。
- `@flag` 走 `setprop` 与走 `ucontrol flag` 结果相同，但 `setprop` 不会为读值而创建 LogicAI；只是想改标记时 `setprop` 更轻。
- 状态效果键必须带 `@status-` 前缀；`setprop` 没有裸名自动补前缀逻辑，写成 `@burning` 之类会因变量未定义（null）而静默无效。
- `setprop` 写 `@enabled` 静默无效，开关建筑应改用 `control enabled`。
- 部分方块覆写了 `setProp`：力场发生器的 `@shield` 实际改写 `buildup`，传送带的物品写入上限是自身 `capacity`，不是建筑通用逻辑。
- 单位的 `@x`/`@y` 是 tile 坐标，而 `sensor` 读回来的 `@x`/`@y` 同样是 tile 口径；不要与实体内部世界坐标混用。
- 直接改 `@health` 到 0 会走杀死/摧毁流程，和伤害结算不同：不触发受伤特效，某些 mod 的死亡回调可能行为不一致。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
