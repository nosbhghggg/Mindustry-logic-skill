---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 14 - explosion（制造爆炸伤害）

## 导出格式

```text
explosion <team> <x> <y> <radius> <damage> <air> <ground> <pierce> <effect>
```

共 10 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| team | 伤害归属队伍，写 `@crux` 这类队伍常量或队伍序号；写 `null`（不带 `@`）或任何解析不出队伍的值（非 `Team` 对象、越界序号、未定义变量）都会变成 `null`，此时**伤害所有队伍（包括己方）** |
| x、y | 爆炸中心，tile 坐标，经 `World.unconv()` 转换 |
| radius | **格**为单位，硬夹到最大 100 格 |
| damage | 伤害值；负数时整条被丢弃（服务器端 `if(damage < 0f) return;`） |
| air | 布尔位，是否命中飞行单位 |
| ground | 布尔位，是否命中地面单位；同时决定建筑是否受伤 |
| pierce | 布尔位，映射到 `Damage.damage` 的 `complete`（完全伤害），**不是**“穿透护盾” |
| effect | 布尔位，是否播放爆炸视觉 |

## 行为

- 伤害在服务器（或单人本地）结算：执行端调用 `Call.logicExplosion()`，它本地执行一次 `Damage.damage()`；服务器还会向所有客户端广播不可靠包 `LogicExplosionCallPacket`，客户端收到后在本地再次执行同一函数（含伤害与 `Fx` 播放）。
- 单位侧还要求 `hittable()` 且不与爆炸同队，并走 `checkTarget(air, ground)`：飞行单位只在 `air` 为真时受伤，地面单位只在 `ground` 为真时受伤。命中范围是 `radius + hitSize/2`，伤害距离按 `max(0, dst - hitSize/2)` 计算并代入 `lerp(1 - dist/radius, 1, 0.4)`：中心 100%、边缘约 40%，不会衰减到 0。
- `ground` 为假时**一并跳过建筑伤害**，不只是不打地面单位。
- `pierce` 为真时建筑走 `completeDamage()`：逐格遍历覆盖到的格子，每格上的 `tile.build` 各吃一次全额伤害、无距离衰减；多格建筑（如核心）会在多个覆盖格被重复命中，不是每栋只吃一次。
- `pierce` 为假时建筑走 `tileDamage()`：延迟一帧，从中心按方向做射线式遍历，每格伤害按距离倍率计算（边缘约 0.375 倍）；已造成的伤害按建筑血量累计（`dealt += build.health`），建筑血量吸收并阻断该方向后续射线。
- `team` 非 `null` 时，同队单位与同队建筑不受伤害；`team` 为 `null` 时所有队伍都会受伤。
- `damage` 大于等于 9999999 且 `pierce` 为真时，每个被波及的玩家单位都会触发 `Trigger.exclusionDeath` 事件（解锁 `dieExclusion` 成就），不要求该单位死亡，也不改变伤害、死亡或绕过玩家保护。

## 必要注意事项

- 半径上限 100 格是源码里的 `Math.min(radius, 100)`，写更大的数字不会扩大范围。
- `air` 和 `ground` 都填 `false` 时不会伤到任何东西，但仍会消耗一次网络广播；想要纯视觉效果请改用 `effect`。
- `pierce` 容易误解：护盾照常吸收伤害，`complete` 改变的是建筑的结算方式，不是无视护盾；高伤害触发排除死亡也只是事件，不影响伤害结算。
- `effect` 位的视觉在 `logicExplosion` 内播放：服务器（含 headless）本地不创建 `Fx`，但广播的 `LogicExplosionCallPacket` 会让各客户端再次执行 `logicExplosion` 并播放对应特效（`pierce` 为真时是冲击波，否则是爆炸），不需要另外用 `effect` 指令在各端补；除非客户端本地关闭了特效才会看不到。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
