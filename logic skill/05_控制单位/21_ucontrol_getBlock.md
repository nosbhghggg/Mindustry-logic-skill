---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 21 - ucontrol getBlock（读取格子与建筑）

## 导出格式

```text
ucontrol getBlock x y type building floor
```

共 7 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| x、y | 查询位置的 tile 坐标 |
| type | 输出格子当前 `Block`；普通无方块位置通常为 `@air` |
| building | 输出该格子的建筑对象引用，没有建筑实例时为 `null` |
| floor | 输出覆盖层；覆盖层为 `@air` 时改为输出地板 |

## 行为

- 可查询范围是 `max(unit.range(), unit.type.buildRange)`，单位到目标世界坐标超出该范围时，三个输出全部设为 `null`。
- 范围内但格子不存在（例如地图外）时，三个输出也全部为 `null`。
- 范围内且格子存在时，分别返回当前方块、建筑实例，以及优先于地板的覆盖层内容。

## 必要注意事项

- 坐标和内部距离会从 tile 转为世界单位；范围本身是单位属性，使用世界单位，并非全图查询。
- 这是即时读取，没有专门的结果缓存。建筑或地形随后变化时，需要再次执行才能获得新内容。
- 返回的建筑引用能否用于后续读写、控制或配置，由那些指令各自的链接、距离、队伍与权限检查决定；`getBlock` 本身不授予额外权限。
- 会触发逻辑控制状态并刷新约 10 秒控制计时器；玩家正在控制的单位不能被接管。
