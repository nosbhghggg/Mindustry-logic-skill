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

| 类别 | 示例 |
|---|---|
| 通用状态 | `@type`、`@dead`、`@team`、`@health`、`@maxHealth`、`@x`、`@y`、`@rotation` |
| 建筑物品/液体 | `@totalItems`、`@totalLiquids`、`@itemCapacity`、`@liquidCapacity`、`@firstItem` |
| 建筑电力/运行 | `@totalPower`、`@powerNetIn`、`@powerNetOut`、`@powerNetStored`、`@powerNetCapacity`、`@efficiency`、`@enabled` |
| 建筑对象/载荷 | `@config`、`@payloadType`、`@payloadCount` |
| 单位状态 | `@flag`、`@flying`、`@mining`、`@mineX`、`@mineY`、`@controller`、`@name` |

## 必要注意事项

- 属性不是对每个目标都有效，实际结果取决于具体建筑或单位的重写实现。单位与建筑支持的属性集合不同，例如 `@flag` 是单位属性，别套用到建筑上。摄像头属性这类特权常量对普通处理器不可读。
- 对建筑使用物品/液体内容可读存量；支持载荷的建筑还能按单位类型或方块内容返回载荷数量。
- 建筑的 `@x`、`@y` 以**格**为单位，`@range` 也换算成格。要换成世界像素时乘 8。
- 本指令**没有“必须已链接”的统一限制**，可以感知远程单位或建筑；但其他指令是否接受这个引用，仍要各自检查。
- 读到的对象属性可能是 `null`（不支持、无权限、目标失效）。关键判断前先判空，或改用 `@dead` 检查引用是否还有效。
- `sensor` 只读取当前执行环境中的对象状态，本身不发送网络请求。读到的多人游戏状态是否最新由游戏同步过程决定，不能用建筑状态序列化代码替代这一判断。