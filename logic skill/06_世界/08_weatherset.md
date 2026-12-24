---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 08 - weatherset（开关天气）

## 导出格式

```text
weatherset <weather> <state>
```

共 3 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| weather | 天气常量，如 `@rain` |
| state | 布尔位，非零视为开，零视为关；文本写 `true`/`false` 更直观 |

## 行为

- `state` 为真且该天气当前不活跃：以**强度固定 1、寿命固定 `fadeTime`（240 tick = 4 秒）**创建一个天气实例，风向随机。
- `state` 为真且已经活跃：直接把剩余寿命设为 `fadeTime`（240 tick）——原本不足 4 秒会补到 4 秒，原本超过 4 秒则被截短到 4 秒，并不是单纯续命。
- `state` 为假：只有当它活跃且剩余寿命大于 `fadeTime` 时，才把寿命压到 `fadeTime`，随后按淡出结束；已经只剩不到 4 秒时什么都不做。

## 必要注意事项

- 单次调用只维持约 4 秒。想让天气持续，必须周期性重复把该天气的 `state` 置真（间隔小于 4 秒）；这不是 bug，而是源码里写死的 `WeatherState.fadeTime`。
- 天气内容自己配置的 `duration`（默认 10 分钟）和 `intensity` 在这里被忽略，强度恒为 1，寿命恒为 `fadeTime`。想要原始配置的持续天气，应当用地图编辑器的天气条目而不是本指令。
- `false` 不是“立刻移除”，而是“裁到 4 秒后淡出”；调用后马上 `weathersense` 仍会读到 1。
- `Call.createWeather` 只在 `net.server() || !net.active()`（服务器或非联机本地）真正创建天气，且只有 `net.server()` 才向客户端广播 `CreateWeatherCallPacket`，由客户端收到后创建。多人联机时客户端上的世界处理器执行本指令：不活跃分支的创建调用是 no-op，不会向服务器发请求；已活跃分支则直接改本地天气实例的剩余寿命，等待服务器同步。只有服务器侧世界处理器执行才会真正创建并广播。
- `weather` 解析不到 `Weather` 对象（拼错或写成数字）时整条静默无效。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
