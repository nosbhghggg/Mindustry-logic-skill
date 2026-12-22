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
| `@velocityX`、`@velocityY`、`@speed` | 单位是格/秒（内部乘 `tilesize/60` 或乘 8） |
| `@rotation` | 度 |
| `@flag` | 单位的 `flag` 字段，与 `ucontrol flag` 是同一个值 |
| `@armor` | 最小 0 |
| `@team` | 换队伍；客户端上被忽略（`!net.client()`） |
| `@payloadType` | 只接受 `Block` 或 `UnitType` 对象来塞一个货载，`null` 弹出一个；仅服务器侧 |
| 物品名 | 同时设置单位的搬运物品与数量（数量夹到 `itemCapacity`） |
| 状态效果名（`@burning`） | 设置该状态的剩余时间，**单位是秒**（内部乘 60） |

### 子弹（`Bullet`）

| 键 | 说明 |
|---|---|
| `@health` | 写入的是子弹的 `damage` 字段 |
| `@x`、`@y` | tile 坐标 |
| `@velocityX`、`@velocityY`、`@speed` | 格/秒 |
| `@rotation`、`@team` | 角度、队伍 |
| `@bulletLifetime`、`@bulletTime` | tick 为单位的寿命与已存活时间 |

## 必要注意事项

- 键名拼错或目标不支持该键都是**静默无效**，没有返回位。写完后用 `sensor` 读回确认，比事后 debug 省事。
- `@flag` 走 `setprop` 与走 `ucontrol flag` 结果相同，但 `setprop` 不会为读值而创建 LogicAI；只是想改标记时 `setprop` 更轻。
- 单位的 `@x`/`@y` 是 tile 坐标，而 `sensor` 读回来的 `@x`/`@y` 同样是 tile 口径；不要与实体内部世界坐标混用。
- 直接改 `@health` 到 0 会走杀死/摧毁流程，和伤害结算不同：不触发受伤特效，某些 mod 的死亡回调可能行为不一致。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
