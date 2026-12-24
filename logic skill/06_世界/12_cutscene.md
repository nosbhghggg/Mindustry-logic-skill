---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 12 - cutscene（控制本地镜头与 HUD）

## 导出格式

```text
cutscene <action> <p1> <p2> <p3> <p4>
```

共 6 个 token。未使用的参数位填 `0`。

## 参数

| 参数 | 说明 |
|---|---|
| action | `CutsceneAction` 枚举：`active`、`pan`、`zoom`、`stop`、`shake`、`getHud`、`setHud`，大小写敏感 |
| p1～p4 | 含义随 action 变化，见下表 |

## 各 action

| action | 参数用法 | 行为 |
|---|---|---|
| `active` | `p1` 是输出变量 | 把当前是否处于逻辑过场写成 1/0 |
| `pan` | `p1`=x tile 坐标、`p2`=y tile 坐标、`p3`=移动速度系数、`p4` 忽略 | 置 `logicCutscene = true`，写入共享的 `logicCamPan`（目标世界坐标）与 `logicCamSpeed`（默认界面值 `0.06`，越大越快）；相机每帧按 `lerpDelta` 向 `logicCamPan` 靠近。不设置 `logicCutsceneZoom`，缩放沿用默认值 `-1` 或上次 `zoom` 的值 |
| `zoom` | `p1`= 0～1 的归一化比例（内部 clamp），其余忽略 | 置 `logicCutscene = true`，`logicCutsceneZoom` 设为 clamp 后的值，缩放取 `lerp(minZoom, maxZoom, p1)`：`0` 拉到最远（约 1.5），`1` 推到最近（6）。**不是倍率**，也不是默认 1；不设置 `logicCamPan`/`logicCamSpeed`，镜头仍会向共享的 `logicCamPan`（默认 `(0,0)` 或上次 `pan` 的目标）插值移动 |
| `stop` | 全部忽略 | 只把 `logicCutscene` 置 false，解除输入锁；不复位 `logicHideHud`、`logicCamPan`、`logicCamSpeed`（缩放比例在非过场时由每帧逻辑重置为 `-1`） |
| `shake` | `p1`= 强度（夹到 0～100）、`p2`= 秒（内部乘 60 转 tick） | 叠加屏幕震动，取当前更大的强度与时长 |
| `getHud` | `p1` 是输出变量 | 写入 HUD 是否显示（显示为 1） |
| `setHud` | `p1` 非零 = 显示 HUD，零 = 隐藏 | 设置隐藏标志 |

## 行为

- 过场标志会锁住玩家输入，`pan` 与 `zoom` 都只改变本地相机状态，不改变任何游戏状态。
- `pan` 与 `zoom` 共享 `logicCutscene` 状态及对方参数的默认值/上次值，通常需要配合使用：只执行 `zoom` 不设 `logicCamPan`，镜头每帧向 `(0,0)` 或上次 `pan` 目标移动；只执行 `pan` 不设 `logicCutsceneZoom`，默认 `-1` 算出 `lerp(1.5, 6, -1) = -3`，再被 clamp 到 `minScale()`（最远缩放，约 1.5）。
- `shake` 与 HUD 开关同样只是本地表现与界面状态。

## 必要注意事项

- 指令第一行是 `if(headless) return;`：**专用服务器上整条无效**。它不是“服务器对所有玩家下发”的指令：世界处理器在每台机器上都会执行，`headless` 服务器跑不到，客户端各自跑到自己那一份，镜头因此是“每台机器各来一遍”。
- 各端独立推进，镜头到位的时间取决于该机器上处理器的执行时机，不保证所有玩家在同一 tick 完成同一段演出。
- `pan`/`zoom` 会把玩家输入锁住，流程结束时必须执行一次 `cutscene stop`，否则视角与操作可能一直留在过场状态。
- `cutscene stop` 只置 `logicCutscene = false`，不复位 `logicHideHud`：用 `setHud` 隐藏 HUD 后，要再执行 `setHud 1` 或重置输入状态才会恢复显示。
- 想让镜头停住后不漂移，就在 `pan` 之后不要再改目标；同一 tick 内多个处理器的 `pan` 会以最后执行的那个为准。
- 没有 `explore` 这个 action。旧文档里的“探索/自由视角”写法会直接变成灰色积木。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
