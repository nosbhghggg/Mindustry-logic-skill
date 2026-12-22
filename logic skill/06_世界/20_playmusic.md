---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 20 - playmusic（播放指定乐曲）

## 导出格式

```text
playmusic <name> <interrupt>
```

共 3 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| name | 乐曲名（字符串）。写 `null` 配合 `interrupt` 为真可停掉当前乐曲 |
| interrupt | 布尔位，非零表示打断当前乐曲 |

## 行为

- 名称依次按 `name`、`name.ogg`、`name.mp3`、`music/name.ogg`、`music/name.mp3` 查找已加载资源，都找不到时再尝试从 mod 目录加载；仍找不到则视为 `null`。
- `interrupt` 为真且当前有曲：先停掉当前曲，再尝试播放新曲。
- 播放成功后会置内部 `silenced` 标志，阻止自动音乐管理把你选的曲子淡出换成随机环境曲。

## 必要注意事项

- `interrupt` 为假时**不是排队**：`playOnce()` 开头就是 `if(current != null ...) return`，只要已经有曲子在播，本次请求被直接丢弃。想强制换曲必须写 `interrupt` 为真。
- 传 `null` 且 `interrupt` 为真 = 停止当前曲；传 `null` 且 `interrupt` 为假 = 什么都不做。
- 指令第一行是 `if(headless) return;`：专用服务器上完全没有效果。它是**本机**播放，不会通知其他玩家；联机时想让所有人听到，需要每台客户端本地都执行到这条指令。
- 音量最终受玩家的 `musicvol` 设置和 `state.rules.musicVolume` 共同影响（后者可用 `setrule musicVolume` 调整，夹在 0～1）。
- `name` 需要的是字符串：写成引号包裹的字面量或装着字符串的变量。直接把变量当数字传会得到 `"null"` 这样的名字，查找失败而静默无效果。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
