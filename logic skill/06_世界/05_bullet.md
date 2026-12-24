---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 05 - bullet（生成子弹）

## 导出格式

```text
bullet <result> <from> <index> <x> <y> <rotation> <team> <owner> <damage> <velocityScl> <lifeScl> <aimX> <aimY>
```

共 14 个 token，是 World 指令里参数最多的一条。未使用的位置按默认值写全。

## 参数

| 参数 | 说明 |
|---|---|
| result | 接收子弹对象的变量 |
| from | 弹种来源，决定 `index` 的含义，见下表 |
| index | 武器槽序号、弹药内容对象，或被忽略，取决于 `from` |
| x、y | 起点的 tile 坐标，经 `World.unconv()` 转换 |
| rotation | 出射角度，单位是度 |
| team | 队伍对象或序号；为 null 时依次回退到 `owner` 的队伍、`Team.derelict` |
| owner | 拥有者实体（`Entityc`），可为 `null` |
| damage | **绝对伤害值**；小于 0 时才改用弹种默认伤害 |
| velocityScl、lifeScl | 速度和寿命的倍率，默认写 `1` |
| aimX、aimY | 瞄准点的 tile 坐标，先经 `World.unconv()` 乘 8 转为世界坐标；`BulletType.create` 的 `-1,-1` 哨兵按世界坐标判断，tile 写 `-1` 会得到世界坐标 `-8` 而不命中哨兵，要让世界坐标为 `-1` 需写 tile `-0.125` |

### from 与 index 的搭配

| `from` 类型 | `index` 应为 | 弹种取自 |
|---|---|---|
| `UnitType`（如 `@dagger`） | 武器槽序号，从 0 开始 | `weapons.get(index).bullet`，越界则不生成 |
| `ItemTurret` 方块（如 `@duo`） | 弹药 `Item` 对象（如 `@lead`） | `ammoTypes.get(item)` |
| `LiquidTurret`、`ContinuousLiquidTurret` | `Liquid` 对象 | `ammoTypes.get(liquid)` |
| `PowerTurret`、`ContinuousTurret` | 被忽略，填 `0` | `shootType` |

## 行为

- 按上表解析出 `BulletType`，解析不到就整条返回。
- 调用 `type.create(owner, team, x, y, rotation, damage, velocityScl, lifeScl, null, null, aimX, aimY)`，把返回的子弹对象写入 `result`。
- 角度会叠加弹种自己的 `angleOffset`/`randomAngleOffset`；弹种设了 `ignoreSpawnAngle` 时 `rotation` 被忽略。

## 必要注意事项

- `from` 要的是**内容类型对象**（单位类型或炮塔方块类型），不是炮塔建筑实例。想模仿某座炮塔的攻击，应传 `@duo` 这样的方块名。
- `damage` 不是倍率：写 `1` 表示 1 点伤害。要沿用弹种原伤害就写 `-1`。
- 失败是静默的：`from` 类型不匹配、武器槽越界、弹药不在 `ammoTypes` 里，都只是直接返回，`result` 保留执行前的旧值。
- 弹种自身的规则仍生效：`createChance` 可能让本次不生成（`result` 被写成 `null`）；`spawnUnit` 型弹种不产生子弹，改为产生单位（且只在服务器侧），此时 `result` 也是 `null`。
- 本指令**没有** `net.client()` 守卫。世界处理器在每台机器上都会执行它，服务器和每个客户端各自本地创建子弹，不会由服务器统一下发。多人联机时用它做伤害逻辑要谨慎，建议只在单人/沙盒地图使用。
- 坐标口径全部是 tile 坐标（含 `aimX`/`aimY`），传像素值会把子弹扔到地图外。
- 默认不要依赖 `aimX`/`aimY` 的 `-1` 哨兵细节：哨兵判断发生在 `World.unconv()` 之后，tile `-1` 对应世界坐标 `-8`，不会跳过瞄准格设置。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
