---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 03 - setblock（改写地图格子）

## 导出格式

```text
setblock <layer> <block> <x> <y> <team> <rotation>
```

共 7 个 token。未使用的参数位也要写出。

## 参数

| 参数 | 说明 |
|---|---|
| layer | `TileLayer` 枚举，仅 `floor`、`ore`、`block` 可写 |
| block | 要写入的内容对象引用：`floor` 用地形 `Floor`（如 `@stone`）、`ore` 用矿层 `OverlayFloor`（如 `@ore-copper`）或 `@air`、`block` 用方块 `Block`（如 `@router`）；必须是 `Block` 对象，物品、液体不能当 `block` 参数 |
| x、y | tile 坐标；执行时 `numi()` 截断取整 |
| team | 仅 `block` 层使用；队伍对象或队伍序号，解析不到时用 `Team.derelict` |
| rotation | 仅 `block` 层使用；`clamp(0..3)` |

## 行为

- `floor` 层：只接受 `Floor`，且必须不是覆盖物、不是 `air`；相同则跳过。
- `ore` 层：只接受 `OverlayFloor` 或 `Blocks.air`（用 `@air` 清除矿层）。
- `block` 层：要求 `!isFloor() || air`；只有方块或队伍发生变化时才写入；写入后由 `tile.setNet()` 广播。
- 实际修改发生在服务器，客户端上的执行被 `net.client()` 拦掉，之后依靠地图更新包看到结果。

## 必要注意事项

- `building` 层写进来不会有任何效果：运行时的 `switch` 明确排除了它（`//building case not allowed`）。要改建筑请用 `setprop` 或 `kill`。
- 参数顺序是 `layer` 在首、`block` 在第二，与 `getblock` 同构；不要把方块写在坐标之后。
- `team` 应当写 `@derelict`、`@sharded` 这类队伍常量或队伍序号。裸名 `derelict` 是未定义变量，解析成 null 后恰好也回退到 `derelict`，但依赖这种巧合不可靠。
- 越界坐标、`block` 不是 `Block` 对象（如 `@copper` 是物品 Item，不是 Block，`SetBlockI` 会直接跳过，静默 no-op）、层与内容类型不匹配这三种情况都是静默 no-op，不会报错，也不会给你任何返回位。矿层方块的内容名是 `@ore-copper`。
- 频繁改写地图会向全体玩家广播地图更新包，代价高；避免在循环里逐格刷 `setblock`。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
