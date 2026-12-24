---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 15 - fetch（按队伍枚举对象）

## 导出格式

```text
fetch <type> <result> <team> <index> <extra>
```

共 6 个 token。注意 `index` 在 `extra` 之前，与构造函数里的顺序相反。

## 参数

| 参数 | 说明 |
|---|---|
| type | `FetchType` 枚举，大小写敏感 |
| result | 接收对象或数量的变量 |
| team | 队伍对象（`@sharded`）或队伍序号；**解析不到队伍时整条直接返回，`result` 保持旧值** |
| index | 列表下标，从 0 开始，`numi()` 截断；计数类类型忽略它 |
| extra | 过滤用的**内容对象**：单位类型（`@dagger`）或方块类型（`@router`）；不过滤时写 `null` |

## 类型一览

| type | result | extra 作用 |
|---|---|---|
| `unit` | 单位对象 | 限定单位类型；`null` 表示该队伍全部单位 |
| `unitCount` | 数量 | 同上 |
| `player` | 玩家的单位对象；若玩家乘坐在方块单位（如核心）上，返回该方块单位对应的建筑对象（`block.tile()`，如核心建筑），不是坐标或格子 | 忽略 |
| `playerCount` | 数量 | 忽略 |
| `core` | 核心建筑对象 | 忽略 |
| `coreCount` | 数量 | 忽略 |
| `build` | 建筑对象 | 限定方块类型；`null` 表示全部建筑 |
| `buildCount` | 数量 | 同上 |

## 行为

- 计数类写入数字，其余写入对象引用；对象类越界或该类型缓存为空时写入 `null`。
- 数据源是本地 `TeamData`（服务器权威，客户端是同步副本）；没有 `net.client()` 守卫，各端各读各的副本。
- `unit`/`unitCount` 带 `extra` 时用 `data.unitCache(type)` 缓存列表；建筑带 `extra` 时用 `data.getBuildings(block)`。

## 必要注意事项

- `extra` 是内容对象引用，不是数字 ID。想用序号请配合 `lookup`；把数字塞进 `extra` 会被当成“不过滤”，于是你拿到的是全量列表而不是筛选结果——这是最容易踩的坑。
- 计数类型在文本里仍然要写出 `index` 位，填 `0` 即可（编辑界面会隐藏它，但序列化不省略）。
- 下标顺序不保证稳定：单位死亡或建筑增删后列表会变化，跨帧记住下标并不可靠。遍历时应当每轮重新取 `*Count`，用 `index` 从 0 递增，而不是缓存上一次的位置。
- `team` 写 `null` 或写一个解析不到的名字，`fetch` 什么都不做也不会清零 `result`，容易让人误以为“上一次的对象还在”。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
