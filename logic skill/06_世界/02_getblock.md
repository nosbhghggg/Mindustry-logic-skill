---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 02 - getblock（读取地图格子）

## 导出格式

```text
getblock <layer> <result> <x> <y>
```

共 5 个 token。`layer` 在最前，`result` 紧随其后。

## 参数

| 参数 | 说明 |
|---|---|
| layer | `TileLayer` 枚举：`floor`、`ore`、`block`、`building`，大小写敏感 |
| result | 接收对象引用的变量 |
| x、y | tile 坐标；执行时 `Mathf.round()` 四舍五入取整 |

## 行为

- 读取指定格子的某一层：`floor` 得地形 `Floor`，`ore` 得矿层/覆盖物 `OverlayFloor`，`block` 得方块 `Block`，`building` 得建筑实例 `Building`。
- 坐标越界（`world.tile()` 返回 null）时把 `result` 写成 `null`，不会保留旧值。
- 写入的是对象引用，可直接交给 `sensor`、`setprop`、`control`、`draw image` 等接受相应对象类型的指令。

## 必要注意事项

- `layer` 写错（例如把矿层写成 `overlay`，或大小写不符）会让整条语句在解析期降级为 InvalidStatement（灰色积木），运行时变成 noop。矿层的正确名字是 `ore`。
- 取整方式与 `setblock` 不一致：本指令四舍五入，`setblock` 用 `numi()` 截断。同一坐标传给两者可能落在不同格子。
- 这是只读指令，没有 `net.client()` 守卫，服务器和客户端各读本地副本；地图数据本身由网络同步，因此通常一致。
- 需要建筑的状态时用 `building`，此时返回的是具体建筑实例（可为 null：该格是方块但没有建筑，或建筑已失效）。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
