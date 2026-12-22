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
| id | 音效，写 `@sfx-<文件名>` 常量或对应序号；解析不到时用 `Sounds.none`（静音） |
| volume | 音量，最终封顶 `2` |
| pitch | 音高倍率，Arc 侧夹到约 `0.0001..10` |
| pan | 左右声像，`-1..1`；**定位播放时被忽略**（由相机位置换算） |
| x、y | 仅在 `positional` 为真时使用，**tile 坐标**，经 `World.unconv()` 转换 |
| limit | 布尔位。真 = 同一音效在同一帧内不重复开播，改为给已在播的那个叠音量 |

## 行为

- `positional` 为真：`sound.at(unconv(x), unconv(y), pitch, min(volume, 2), limit)`，音量随距离衰减（低于阈值直接丢弃），并自动计算声像。
- `positional` 为假：`sound.play(min(volume * 玩家音效音量设置, 2), pitch, pan, false, limit)`。注意它会乘上玩家自己的 `sfxvol` 设置，因此不同玩家听到的响度不同。
- 只在执行该指令的那台机器上发声，不产生网络包。

## 必要注意事项

- 第一位是 `boolean` 字段，文本用 `Boolean.valueOf` 解析：**写数字 `1` 会被当成 `false`**。这条指令的 token 数也因此是 9 个而不是 8 个。
- `limit` 对应 Arc 的 `checkFrame`：为真时同一音效在极短间隔（默认约一帧）内不会重新开播，而是提高已有声部的音量。高频循环里想要每下都响，就得写 `false`，但那样容易糊成一片噪声。
- 音效常量名来自音频文件名（`core/assets/sounds`），前缀统一是 `@sfx-`；mod 通过 data patch 加入的音效从更大的 id 段开始注册，同样有 `@sfx-` 名字。
- 专用服务器（headless）上播放等于什么都没发生；联机时这条指令由各客户端各自执行，因此它是“本机音效”，不是“通知全体玩家”。要通知全体玩家请用 `message`。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
