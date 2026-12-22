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
| `pan` | `p1`=x tile 坐标、`p2`=y tile 坐标、`p3`=移动速度系数、`p4` 忽略 | 置 `logicCutscene = true`，相机每帧按 `lerpDelta(目标, 系数)` 靠近目标；系数无量纲，默认界面值 `0.06`，越大越快 |
| `zoom` | `p1`= 0～1 的归一化比例（内部 clamp），其余忽略 | 置过场标志，缩放取 `lerp(minZoom, maxZoom, p1)`：`0` 拉到最远，`1` 推到最近。**不是倍率**，也不是默认 1 |
| `stop` | 全部忽略 | 解除 `logicCutscene`，恢复玩家输入与镜头 |
| `shake` | `p1`= 强度（夹到 0～100）、`p2`= 秒（内部乘 60 转 tick） | 叠加屏幕震动，取当前更大的强度与时长 |
| `getHud` | `p1` 是输出变量 | 写入 HUD 是否显示（显示为 1） |
| `setHud` | `p1` 非零 = 显示 HUD，零 = 隐藏 | 设置隐藏标志 |

## 行为

- 过场标志会锁住玩家输入，`pan` 与 `zoom` 都只改变本地相机目标，不改变任何游戏状态。
- `shake` 与 HUD 开关同样只是本地表现与界面状态。

## 必要注意事项

- 指令第一行是 `if(headless) return;`：**专用服务器上整条无效**。它不是“服务器对所有玩家下发”的指令：世界处理器在每台机器上都会执行，`headless` 服务器跑不到，客户端各自跑到自己那一份，镜头因此是“每台机器各来一遍”。
- 各端独立推进，镜头到位的时间取决于该机器上处理器的执行时机，不保证所有玩家在同一 tick 完成同一段演出。
- `pan`/`zoom` 会把玩家输入锁住，流程结束时必须执行一次 `cutscene stop`，否则视角与操作可能一直留在过场状态。
- 想让镜头停住后不漂移，就在 `pan` 之后不要再改目标；同一 tick 内多个处理器的 `pan` 会以最后执行的那个为准。
- 没有 `explore` 这个 action。旧文档里的“探索/自由视角”写法会直接变成灰色积木。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
