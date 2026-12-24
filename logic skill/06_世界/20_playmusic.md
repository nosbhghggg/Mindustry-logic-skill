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

- 名称依次按 `name`、`name.ogg`、`name.mp3`、`music/name.ogg`、`music/name.mp3` 查找已加载资源，都找不到时再尝试从 mod 目录加载；仍找不到则得到 `null` 曲目。内置曲目名为 `game1`–`game9`、`boss1`、`boss2`、`editor`、`fine`、`land`、`launch`、`menu`；data patch 音乐注册名是 `dp-<name>`（空格转 `_`），必须带 `dp-` 前缀，且仅在非 headless 时注册。
- `interrupt` 为真（界面默认值）且当前有曲：先停掉当前曲，再尝试播放新曲。
- 播放成功后置内部 `silenced` 标志，阻止自动音乐管理把你选的曲子淡出换成随机环境曲；名字解析失败得到 `null` 曲目时，若 `current` 也为 `null`（包括刚被 `interrupt` 停掉），`if(current == music)` 仍成立而置 `silenced`。只有 `interrupt` 为假且当前已有曲在播时才真正无操作。

## 必要注意事项

- `interrupt` 为假时**不是排队**：`playOnce()` 开头就是 `if(current != null ...) return`，只要已经有曲子在播，本次请求被直接丢弃。想强制换曲必须写 `interrupt` 为真。
- 传 `null` 且 `interrupt` 为真 = 停止当前曲并置 `silenced`；传 `null` 且 `interrupt` 为假：当前无曲时仍会置 `silenced`，当前有曲在播时才什么都不做。
- 指令第一行是 `if(headless) return;`：专用服务器上完全没有效果。逻辑建筑在每个对等端本地执行同一段代码，各客户端会自动执行到这条指令并各自在本机播放，通常所有玩家都能听到，不需要额外让客户端都执行；各人音量受自己的 `musicvol` 与 `rules.musicVolume` 影响。
- 音量最终受玩家的 `musicvol` 设置和 `state.rules.musicVolume` 共同影响（后者可用 `setrule musicVolume` 调整，夹在 0～1）。
- `name` 需要的是字符串：写成引号包裹的字面量或装着字符串的变量。传数字变量或未定义变量会转成字符串 `"null"` 去查曲目，查找失败得到 `null` 曲目；此时后果见上：`interrupt` 为真或当前无曲都会置 `silenced`，不一定是无效果。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
