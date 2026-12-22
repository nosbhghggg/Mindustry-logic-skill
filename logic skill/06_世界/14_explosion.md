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
| team | 伤害归属队伍，写 `@crux` 这类队伍常量或队伍序号；写 `null`（不带 `@`）表示不限队伍 |
| x、y | 爆炸中心，tile 坐标，经 `World.unconv()` 转换 |
| radius | **格**为单位，硬夹到最大 100 格 |
| damage | 伤害值；负数时整条被丢弃（服务器端 `if(damage < 0f) return;`） |
| air | 布尔位，是否命中飞行单位 |
| ground | 布尔位，是否命中地面单位；同时决定建筑是否受伤 |
| pierce | 布尔位，映射到 `Damage.damage` 的 `complete`（完全伤害），**不是**“穿透护盾” |
| effect | 布尔位，是否播放爆炸视觉 |

## 行为

- 服务器独占：指令开头是 `if(net.client()) return;`，实际伤害在 `Call.logicExplosion()` 里结算，再由实体与方块状态同步给各端。
- 单位侧走 `unit.checkTarget(air, ground)`，即飞行单位只在 `air` 为真时受伤、地面单位只在 `ground` 为真时受伤；伤害随距离线性衰减。
- `ground` 为假时**一并跳过建筑伤害**，不只是不打地面单位。
- `pierce` 为真时建筑走 `completeDamage()`：按半径遍历覆盖格，每栋建筑吃全额伤害、无距离衰减；为假时走 `tileDamage()`，有衰减并延迟一帧结算。
- 同队单位与同队建筑不受伤害。
- `damage` 大于等于 9999999 且 `pierce` 为真、命中玩家单位时，触发排除死亡处理（绕过玩家免死）。

## 必要注意事项

- 半径上限 100 格是源码里的 `Math.min(radius, 100)`，写更大的数字不会扩大范围。
- `air` 和 `ground` 都填 `false` 时不会伤到任何东西，但仍会消耗一次网络广播；想要纯视觉效果请改用 `effect`。
- `pierce` 容易误解：护盾照常吸收伤害，`complete` 改变的是**建筑的结算方式**和玩家的排除死亡，不是无视护盾。
- `effect` 位控制的视觉在 `logicExplosion` 内播放，而该函数只在服务器执行；服务器 `headless` 时 `Effect.shouldCreate()` 直接拦截，所以客户端看不到这层爆炸特效，需要爆炸画面时另外用 `effect` 指令在各端补。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
