---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 09 - ucontrol boost（助推升降）

## 导出格式

```text
ucontrol boost enable 0 0 0 0
```

共 7 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| enable | 假（`0`、约 `0` 或 `null`）为关闭；真（数值绝对值 ≥ 0.00001，通常写 `1`；对象非 `null`）为开启 |
| p2～p5 | 未使用，填 `0` |

## 行为

- 将布尔值保存到 LogicAI 的 `boost` 状态。
- 对 `canBoost` 且非飞行类型的单位，LogicAI 每帧调整 elevation：请求 `boost`、站在固体方块上，或正在飞行但无法降落时升高，否则下降。
- 升降使用单位类型自身的上升与下降速度；`elevation` 又会影响可助推单位的移动速度等现有单位机制。

## 必要注意事项

- `boost 0` 只是取消主动助推请求，不能强行穿过固体地形降落；无法安全降落时单位仍会保持升空。
- 飞行类型单位跳过这段 elevation 调整，因此不会靠该指令获得额外升空效果。
- LogicAI 的射击条件是 `shoot && !(unit.type.canBoost && boost)`。所以**可助推单位在 `boost` 为真时会禁止逻辑请求开火**，即使另一个分支不调整其 elevation。
- 会触发逻辑控制状态并刷新约 10 秒控制计时器；普通处理器仍受规则、队伍和控制器限制。
