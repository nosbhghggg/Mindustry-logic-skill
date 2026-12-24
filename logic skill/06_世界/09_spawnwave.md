---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 09 - spawnwave（触发波次出怪）

## 导出格式

```text
spawnwave <x> <y> <natural>
```

共 4 个 token。坐标在前，`natural` 在后；编辑界面把 `natural` 显示在最左边，导出顺序并非如此。

## 参数

| 参数 | 说明 |
|---|---|
| x、y | 出怪点 tile 坐标，经 `World.unconv()` 转为世界坐标 |
| natural | 布尔位。真表示“走正常波次流程”，假表示“在指定点重放当前波的编组” |

## 行为

- `natural` 为真：调用 `logic.skipWave()`，等价于玩家跳过等待——生成敌方波次、`state.wave++`、按 `waveSpacing` 重置 `state.wavetime`（战役下再乘难度系数 `waveTimeMultiplier`），并触发 `WaveEvent`。
- `natural` 为假：遍历 `state.rules.spawns`，对每个符合条件的编组取 `getSpawned(state.wave - 1)` 的数量，在给定坐标附近半径 2 格内随机散布并逐个生成。
- 编组过滤规则：`group.type` 为空跳过；`group.spawn != -1` 且与 `Point2.pack(x, y)` 不相等也跳过。也就是说在编辑器里绑定了固定出生点的编组，只有坐标截断取整后等于该出生点才会出怪。
- 服务器独占：指令开头是 `if(net.client()) return;`。

## 必要注意事项

- 固定出生点匹配用 `Point2.pack(x.numi(), y.numi())`，`numi()` 向零截断，所以 `10.9` 也会命中 `(10, y)` 的出生点；实际生成基准位置仍用未截断的浮点 tile 坐标。
- `natural` 为假时不改 `state.wave`、不重置 `state.wavetime`、不触发 `WaveEvent`、不播放冲击波；它只是把兵丢出来。因此用它刷兵时波次计数与出怪编组的进度不会前进。
- 出怪数量取决于 `state.wave - 1` 时的编组进度（受 `begin`/`end`/`spacing`/`max` 等限制），所以低波次时可能一个都不出。
- 编组队伍取 `group.team`，为空时回退 `state.rules.waveTeam`。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
