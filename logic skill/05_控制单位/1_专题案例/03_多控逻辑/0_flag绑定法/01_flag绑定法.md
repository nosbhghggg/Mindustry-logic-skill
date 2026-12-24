---
mindustry: "160.5"
kind: example
checks: [source, parser]
gameVerified: false
---
# 01 - flag 绑定法

## 场景与代码

让一个处理器同时独占固定数量的同类单位：给它们写同一个按处理器坐标生成的 `flag`，定期统计带标记且仍由本处理器控制的单位数，不足就补，过多就清。完整代码在同目录的 `.mlog` 文件中。

## 接口

- 链接建筑：无。
- 单位类型写死在三处 `ubind` 上，都是 `@poly`。
- `unitCN`：目标单位数，默认 2。
- `unitN`：当前由本处理器控制、`flag` 等于 `unFlag` 的单位数；只统计 `@controlled == @ctrlProcessor` 且 `@controller == @this` 的单位。
- `firstUnit`：本轮统计遇到的第一个单位，用来判断是否绕回起点。
- `unFlag`：由处理器坐标算出的归属编号，`floor(@thisx) * 1000 + floor(@thisy) + 2`。末尾加 2 避开 0 与 1（以及小于 1 的近零标记区间），同时保证普通归属编号落在 `> 1` 的闸门之上。
- 定时用 `@second`，每约 5 秒做一次全量统计。首次上电时 `second` 为 0，`@second` 不小于它，所以第一轮立即统计，之后每约 5 秒一次。

## 核心流程

1. 初始化：`initial` 为假时按处理器坐标计算 `unFlag`（含 `+2`），置 `initial` 为真。
2. `@second` 小于 `second` 时直接跳到第二段，每轮只处理一个单位，不做统计；否则进入统计段。
3. 统计段：先 `ubind @poly`，若 `@unit` 为空就 `end`，下一轮再试（不在空场里死等）；把 `unitN` 清零并记下 `firstUnit`。
4. 统计循环：每轮读 `firstUnit` 的 `@dead`，它死亡就跳回统计段重新遍历；否则检查当前 `@unit` 的 `@controlled == @ctrlProcessor`、`@controller == @this`、`@flag == unFlag`，全部成立才让 `unitN` 加 1。再 `ubind` 下一个单位，只要还没绕回 `firstUnit` 就继续。绕回后把 `second` 推后 5 秒，顺延进入第二段。
5. 第二段先 `ubind @poly`，`@unit` 为空直接 `end`。读 `flag`：`flag` 不为 0（容差 1e-6 之外）跳到已标记分支 `L20`；`flag` 为 0 时，若 `unitN >= unitCN` 就结束，否则读 `@controlled`，只认领 `@controlled == 0` 的空闲单位：写 `unFlag` 并让 `unitN` 加 1。
6. 已标记分支 `L20`：`flag` 不等于 `unFlag` 直接结束；等于 `unFlag` 时再复检 `@controlled == @ctrlProcessor` 与 `@controller == @this`，失败直接结束，不继续移动也不清 `flag`。复检通过后，若 `unitN <= unitCN` 就执行 `ucontrol move` 移到处理器位置；若 `unitN > unitCN`，把 `unitN` 减 1 并写 `flag = 0` 释放多余单位，然后结束。

## 为什么要绕回起点

`ubind` 每次给的是场上一个同类单位，没有「下一个」的语义。要遍历全部同类单位，只能记下本轮遇到的第一个单位，绑到再次出现同一个引用为止。

这也决定了它的开销：每轮要统计遍所有同类单位读一次状态和 `flag`。单位越多越慢，这是它被淘汰的主要原因。

## 已修复的问题与遗留局限

1. **归属编号**：原始转录写死 `114514`，两个逻辑用同一个值就会互相抢单位；当前版本改为按处理器坐标生成 `unFlag` 并 `+ 2`。坐标相同的多个处理器仍会算出同一编号，需要人工分配唯一编号。
2. **三处 `ubind`**：单位类型散落在三处，改类型要同步改三处，漏一处就出现「前面绑 A、后面绑 B」的错位。
3. **控制状态复检**：原始版本只认 `flag`，不检查 `@controlled` 和 `@controller`。当前版本只在 `@controlled == 0` 时认领空闲单位，并在统计、移动和清标记前复检 `@controlled == @ctrlProcessor` 与 `@controller == @this`，玩家或编队接管的单位不会被继续移动，也不会虚增 `unitN`。
4. **空场处理**：没有 `@poly` 时，两处 `ubind` 后都会判断 `@unit` 为空并结束本轮，不会卡在统计循环里空转。
5. **控制速度低**：每轮只处理一个单位，完整统计也要遍历全部同类单位。

## 限制

- 这是社区原始版本的转录改写，用行号跳转写成，未在真机验证；这里只做了源码核对与 token、枚举和标签校验。标签名保留原行号。
- 归属编号按处理器坐标生成并 `+ 2`，避开 0、1 与近零标记区间；同一坐标放置多个处理器时仍会冲突。
- 单位类型仍写死在三处 `ubind @poly` 上；空场时每轮都会重新尝试绑定，直到场上出现可用单位。
