---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 26 - clientdata（客户端向服务器送数据）

## 导出格式

```text
clientdata <channel> <value> <reliable>
```

共 4 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| channel | 频道名，必须是字符串对象（引号字面量或存着字符串的变量），不是字符串时整条静默无效 |
| value | 数值，或 `TypeIO.writeObject` 白名单内的对象（字符串、`Content`、建筑、单位、队伍、`LAccess`、`Point2`/`Vec2` 及数组等）；`Bullet` 与 `Seq` 写成 `null`，其他对象抛 `IllegalArgumentException` |
| reliable | 非 0 走可靠通道（TCP），0 走不可靠通道（UDP，丢包不补发） |

## 行为

- 方向是**客户端 → 服务器**：生成的 `Call.clientLogicData*` 只在 `net.client()` 为真时 `net.send`；`Net.client()` 仅在非服务器且联机激活时成立，所以单机、主机/服务器本地执行既不发送也不调用本地回调，完全无效。只有多人客户端会发送到服务器的 `netServer.logicClientData*` 处理函数。
- 服务器收到后，按频道名查已注册的处理回调列表，逐个把 `(发送者玩家, 值)` 交给 mod 注册的监听函数；没有任何监听者时数据被直接丢弃。
- 编译期还有一道开关：`state.rules.allowLogicData` 为假时，这条语句在装配阶段就返回 null，**根本不会进入指令表**。该字段默认 false，而且不在 `setrule` 的 `LogicRule` 枚举里，逻辑自己打不开它——只能由地图规则数据或 mod 置为真。
- 该积木在游戏内是隐藏的（`hidden()`），编辑器面板里不出现，只能靠手改代码文本导入。

## 必要注意事项

- 它**不是**逻辑可读的广播：发送的内容不会出现在任何处理器能 `read`/`sensor` 的地方，Logic 侧也没有对应的“收数据”指令。收到数据的是 mod 的 Java 回调，所以这是给 mod 作者用的通道，不是关卡脚本的通用消息总线。
- 纯 vanilla 地图里默认无接收者：不装处理该频道的 mod，`clientdata` 发什么都不会有反馈，排查方向应该是“有没有 mod 监听”而不是“参数写得对不对”。
- 与 `sync` 区分：`sync` 是严格的单向服务器→客户端同步（只有服务器/主机执行才广播，客户端执行无效，不可靠）；`clientdata` 是客户端专门送到服务器的一对一数据（可按需可靠）。
- `channel` 写成裸单词（未赋值的变量）会得到 null 或数字，源码要求字符串，否则静默不发送；引号要真的写在代码里。
- 不可靠通道没有顺序与送达保证，交互按钮一类“点一次必须生效”的内容请用 `reliable 1`。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
