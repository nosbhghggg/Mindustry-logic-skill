---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 04 - lookup（按逻辑 ID 查找内容）

## 导出格式

```text
lookup <type> <result> <id>
```

共 4 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| type | `block`、`unit`、`item`、`liquid`、`team` |
| result | 接收对象引用的变量 |
| id | 逻辑 ID；执行时截断为整数 |

## 行为

- 按逻辑 ID 返回对应的内容对象，结果始终是对象写入。拿到后可以用 `strictEqual` 与内容常量比较，也可以直接传给接受内容对象的指令。
- `team` 是特例：返回队伍对象，而不是可解锁内容。
- ID 越界或映射项不存在时返回 `null`，不报错。

## 遍历上限

| 类型 | 可用遍历上限 |
|---|---|
| `block` | `@blockCount` |
| `unit` | `@unitCount` |
| `item` | `@itemCount` |
| `liquid` | `@liquidCount` |
| `team` | 固定接受 0～255，没有对应的数量环境变量 |

遍历全部内容的常规写法是：用一个索引变量从 0 开始，每轮 `lookup` 一次并递增，索引达到对应数量环境变量时跳出循环。

## 必要注意事项

- **逻辑 ID 不是内容 ID。** 方块、单位、物品和液体使用 `logicids.dat` 建立的独立映射，游戏内部的内容 ID 与逻辑 ID 不保证相同。`sensor` 读到的 `@id` 是内容 ID，不能直接当 `lookup` 的索引使用。
- 模组环境可能改变映射与数量，遍历一律使用对应的数量环境变量，不要硬编码内容总数。
- 结果为 `null` 时不要继续往下传给控制类指令；先判空再使用，否则后续指令会安静地作用在空对象上。
- 按逻辑 ID 取到的对象是内容定义（例如“铜这种物品”），不是场上某个具体的建筑或单位实例。