---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 04 - sensor（读取对象属性）

## 导出格式

```text
sensor <output> <from> <type>
```

共 4 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| output | 接收结果的变量 |
| from | 被读取的对象：建筑、单位、`@unit`、`@this` 等 |
| type | 属性常量（如 `@health`），或物品/液体等内容对象（如 `@copper`、`@water`） |

## 行为

1. 目标为 `null` 且属性是 `@dead`：直接返回数字 1。这是判断“引用已失效”的常用手段。
2. 目标可感知（`Senseable`）时：属性是物品或液体等内容则读对应存量；属性是 `LAccess` 常量则先尝试取对象结果，没有对象结果时再取数值结果。
3. 字符串和 `Seq` 这类不可感知对象可以用 `@size` 或 `@bufferSize` 读长度。
4. 未识别、无权限或不支持的属性返回 `null`。

很多数值实现的“不支持”分支返回 NaN，写入变量时会转成 `null`，所以不要期待统一的 0 或 NaN 输出。

## 常用属性

| 属性 | 适用对象 | 返回类型或说明 |
|---|---|---|
| `@type` | 建筑、单位 | 对象：建筑返回方块，单位返回单位类型 |
| `@dead` | 建筑、单位 | 数值 1/0；引用为 `null` 且读 `@dead` 时也直接返回 1 |
| `@team` | 建筑、单位 | 数值：队伍编号，不是队伍对象 |
| `@health`、`@maxHealth`、`@x`、`@y`、`@rotation`、`@range` | 建筑、单位 | 数值；`@x`、`@y`、`@range` 以格为单位 |
| `@totalItems`、`@itemCapacity` | 建筑、单位 | 数值 |
| `@totalLiquids`、`@liquidCapacity`、`@totalPower`、`@powerNetIn`、`@powerNetOut`、`@powerNetStored`、`@powerNetCapacity`、`@efficiency`、`@enabled` | 建筑 | 数值 |
| `@firstItem` | 建筑、单位 | 对象或 `null`：首个物品 |
| `@config` | 建筑 | 对象或 `null`：当前配置值（仅方块允许感测配置时） |
| `@payloadType`、`@payloadCount` | 建筑、单位 | `@payloadType` 是对象或 `null`（当前载荷对应的单位类型或方块）；`@payloadCount` 是数值 |
| `@flag`、`@flying`、`@mining`、`@mineX`、`@mineY` | 单位 | 数值；这些是单位属性 |
| `@name` | 单位实例、方块/单位类型/物品/液体、队伍 | 单位实例仅在玩家控制时返回玩家名，AI/LogicAI 单位返回 `null`；方块/单位类型/物品/液体返回内部名，队伍返回队名；建筑实例返回 `null` |
| `@controlled` | 单位、建筑 | 数值控制类型码，不是布尔：单位 0/1/2/3（`@ctrlProcessor` 为 1、`@ctrlPlayer` 为 2、`@ctrlCommand` 为 3，0 为其他或无效）；建筑仅在玩家操控控制类建筑时为 2，否则 0 |
| `@building`、`@breaking` | 单位 | 对象或 `null`：建造/拆除计划位置上的建筑，不是 1/0 |
| `@controller` | 单位 | 对象：逻辑 AI 控制时返回所属处理器建筑，否则返回单位自身；无效单位返回 `null` |
| `@id` | 方块、单位类型、物品、液体、队伍 | 数值逻辑编号；建筑、单位实例返回 `null`，需要先读 `@type` 再对内容读 `@id` |
| `@cameraX`、`@cameraY`、`@cameraWidth`、`@cameraHeight` | 建筑、单位 | 特权属性，普通处理器读取结果为 `null` |
| `@size`、`@bufferSize` | 建筑、单位、消息建筑、显示屏、字符串/`Seq` | 数值：`@size` 对建筑是方块尺寸、对单位是尺寸（格）；`@bufferSize` 对消息建筑是文本长度、对显示屏是命令队列长度；字符串与 `Seq` 这类不可感知对象的两个属性都读长度 |

## 必要注意事项

- 属性不是对每个目标都有效，实际结果取决于具体建筑或单位的重写实现；上表只是常用项，未列出的属性可能由特定建筑单独支持，也可能返回 `null`。
- 对建筑使用物品/液体内容可读存量；支持载荷的建筑还能按单位类型或方块内容返回载荷数量。
- 建筑和单位的 `@x`、`@y` 以**格**为单位，`@range` 也换算成格。要换成世界像素时乘 8。
- 本指令**没有“必须已链接”的统一限制**，可以感知远程单位或建筑；但其他指令是否接受这个引用，仍要各自检查。
- 读到的对象属性可能是 `null`（不支持、无权限、目标失效）。关键判断前先判空，或改用 `@dead` 检查引用是否还有效。
- `sensor` 只读取当前执行环境中的对象状态，本身不发送网络请求。读到的多人游戏状态是否最新由游戏同步过程决定，不能用建筑状态序列化代码替代这一判断。