---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 19 - playsound（播放音效）

## 导出格式

```text
playsound <positional> <id> <volume> <pitch> <pan> <x> <y> <limit>
```

共 9 个 token。第一位是布尔开关，不是音效名。

## 参数

| 参数 | 说明 |
|---|---|
| positional | 布尔字面量 `true`/`false`：真表示按坐标定位播放，假表示全局播放 |
| id | 音效，写 `@sfx-<文件名>` 常量或对应序号；越界数字回退 `Sounds.none`（静音）。未定义变量（null）的 `numi()` 为 0、任意非空对象为 1，会分别播放 id 0/1 的 `acceleratorCharge`/`acceleratorConstruct`，不是静音 |
| volume | 音量，最终封顶 `2` |
| pitch | 音高倍率，Arc 侧夹到约 `0.0001..10` |
| pan | 左右声像，`-1..1`；**定位播放时被忽略**（由相机位置换算） |
| x、y | 仅在 `positional` 为真时使用，**tile 坐标**，经 `World.unconv()` 转换 |
| limit | 布尔位。真 = 同一音效在 16ms 窗口（Arc `Sound.minInterval`）内不重新开播；窗口内仅当新 volume 大于上次 volume 时提升已有声部音量，否则忽略 |

## 行为

- `positional` 为真：按坐标定位播放，最终音量为 `min(volume, 2) * 距离衰减 * sfxVolume`（同样乘玩家自己的 `sfxvol`），乘完低于 0.01 直接丢弃，并自动计算声像。
- `positional` 为假：全局播放，最终音量为 `min(volume * sfxVolume, 2)`，按 `pan` 定位左右。两个分支都受玩家自己的 `sfxvol` 设置影响，不同玩家听到的响度不同。
- 不产生网络包；逻辑建筑在每个对等端本地执行同一段代码（无客户端守卫），各客户端会各自执行这条指令并在本机发声。

## 必要注意事项

- 第一位是 `boolean` 字段，文本用 `Boolean.valueOf` 解析：**写数字 `1` 会被当成 `false`**。这条指令的 token 数也因此是 9 个而不是 8 个。
- `limit` 对应 Arc `Sound.play` 的 `checkFrame`：窗口是 `minInterval = 16ms`（按时间，不是按帧）；窗口内若新 volume 不大于上次 volume 则直接忽略，大于时才把已有声部音量上调（不超过新 volume 的 1.25 倍）。
- 音效常量名来自音频文件名（`assets/sounds`），前缀统一是 `@sfx-`；mod 通过 data patch 加入的音效注册名是 `dp-<name>`（空格转 `_`），常量写 `@sfx-dp-<name>`，id 从 100001 起，且只在非 headless 且音频初始化后写入逻辑常量表。
- 专用服务器（headless）上播放等于什么都没发生；联机时每个对等端本地执行同一段逻辑，各客户端都会各自播放，通常所有玩家都能听到，各自声像/衰减按自己相机，不需要发网络包或改用 `message`。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
