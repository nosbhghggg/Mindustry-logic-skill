---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 24 - uradar（单位雷达搜索）

## 导出格式

```text
uradar <target1> <target2> <target3> <sort> 0 <order> <output>
```

共 8 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| target1～target3 | 三个 `RadarTarget` 筛选器，目标必须同时满足全部条件 |
| sort | `RadarSort` 排序依据 |
| 第 5 个参数 | 单位版固定占位 `0`；构建指令时搜索来源始终是 `@unit` |
| order | 真（数值绝对值 ≥ 0.00001，通常写 `1`；对象非 `null`）为正向优先；假（`0`、约 `0` 或 `null`）为反向优先，具体见下表 |
| output | 输出找到的单位对象；没有结果或绑定不可用时为 `null` |

### 筛选器

| 值 | 条件 |
|---|---|
| any | 不限制 |
| enemy | 其他队伍，且排除 derelict |
| ally | 与雷达单位同队 |
| player | 玩家单位 |
| attacker | 可射击单位 |
| flying | 当前处于飞行状态 |
| boss | Boss 单位 |
| ground | 当前处于落地状态 |

### 排序与 order

| sort | order 为真 | order 为假 |
|---|---|---|
| distance | 最近优先 | 最远优先 |
| health | 当前生命最高优先 | 当前生命最低优先 |
| shield | 护盾最高优先 | 护盾最低优先 |
| armor | 装甲最高优先 | 装甲最低优先 |
| maxHealth | 最大生命最高优先 | 最大生命最低优先 |

## 行为

- 以 `@unit` 为中心，在 `unit.range()`（单位类型 `maxRange`）内搜索可被选中的单位，排除自身，再应用三个 AND 筛选条件并返回排序最优者。
- 搜索和输出对象引用都由当前绑定单位完成，不需要雷达建筑。
- 单位版使用 LogicAI 的缓存：**同一条 `uradar` 指令在同一单位 LogicAI 上重复执行时，通常要等待约 40 tick 的雷达周期后才重新搜索**，期间返回缓存对象。

## 必要注意事项

- 缓存键与具体指令实例及单位 LogicAI 有关，不是简单的“参数相同就全处理器共用”。仅修改运行时 order 变量不会强制同一条指令立即重算；缓存对象也可能已经移动或失效。
- `uradar` 会创建或复用 LogicAI，但**不会刷新控制计时器**。首次接管时经 `checkLogicAI(..., true)` 创建 LogicAI，初始计时约 600 tick；若之后始终只执行 `uradar`，约 10 秒超时仍会恢复默认 AI，需要持续控制时应执行其他会刷新计时的控制指令。
- `uradar` 没有 `logicUnitControl` 检查（与 `ubind`、`ulocate`、`ucontrol` 不同），地图规则关闭时普通处理器仍可搜索同队目标；但它仍要求来源单位属于本队（特权处理器除外）且控制器 `isLogicControllable()` 为真，玩家正在控制的单位不能作为雷达来源。范围内筛选还会检查目标是否可被选中和各队伍条件。
- 不要把建筑版 radar 的固定 30 tick 计时与单位版混淆；此处使用的是 LogicAI 的约 40 tick 周期。
