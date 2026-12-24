---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 11 - message（发送打印缓存为游戏消息）

## 导出格式

```text
message <type> <duration> <outSuccess>
```

共 4 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| type | `MessageType` 枚举：`notify`、`announce`、`toast`、`mission` |
| duration | 秒数；只有 `announce` 和 `toast` 真正使用它 |
| outSuccess | 结果变量，通常写 `@wait`；也可以是你自己的变量 |

## 四种类型

| type | 显示位置 | duration | 占用判定 |
|---|---|---|---|
| `announce` | 屏幕正中黑底描边文字，淡出 | 生效（淡出时长） | 上一个 announce/toast 还在屏上则冲突 |
| `toast` | 屏幕顶部黑条 | 生效（停留 0.9 倍 + 淡出 0.1 倍） | 同上，两者共用同一个公告槽 |
| `notify` | 屏幕顶部带图标的提示，附播放音效 | 忽略；滑入 1 秒 + 停留约 2.5 秒 + 滑出 1 秒，总可见约 4.5 秒 | 距最近一次提示出现不足 3.5 秒（`hasToast()`）则冲突 |
| `mission` | HUD 的任务行，常驻直到被覆盖 | 忽略 | 从不冲突 |

## 行为

- 执行时先把 `outSuccess` 预置为 `1`，表示“已发出”。
- 文本取自打印缓存（与 `print` 共用，上限 400 字符），经过 `UI.formatIcons()` 处理图标标记；若整串以 `@` 开头且该键存在于全局语言包，则替换成本地化文本。
- 冲突时：如果 `outSuccess` 就是内置的 `@wait`，指令回退一条指令并让出本 tick（`counter--` + `yield`），表现为**阻塞等待**直到槽位空出；否则把 `outSuccess` 写成 `0`，由你自行重试。
- 只要没有冲突就发送并清空打印缓存；`headless`（专用服务器）上除 `mission` 之外的类型被直接吞掉并清空缓存，`outSuccess` 仍报 `1`。

## 必要注意事项

- `outSuccess` 的含义是“通道没被占用”，不是“文字是否真的被玩家看到”。专用服务器上 announce/notify/toast 返回 `1` 却什么都不会显示。
- `notify` 与 `toast` 都会被 `hasToast()`/`hasAnnouncement()` 判定，且这些状态同样由游戏自身的 UI 提示设置。连续下发消息时把 `outSuccess` 写成 `@wait` 最省事，但注意它会真的让处理器卡在那条指令上。
- 各客户端各自执行本地 UI，`mission` 改的是各自 `state.rules.mission`；服务器重新下发规则时（如玩家加入）会覆盖它。
- 缓存为空时也会照常发出一条空消息并返回 `1`；Logic 里没有读取缓存长度的手段，只能靠自身流程保证发送前已经 `print` 过内容。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
