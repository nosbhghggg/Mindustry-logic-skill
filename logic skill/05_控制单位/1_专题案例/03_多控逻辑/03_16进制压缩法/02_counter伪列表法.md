---
mindustry: "160.5"
kind: example
checks: [source, parser]
gameVerified: false
---
# 02 - @counter 伪列表法

## 场景与代码

把单位引用存进 `un1`…`un6` 这些普通变量，用 `@counter` 偏移实现 switch-case 式的分派，每轮轮转控制一个单位。完整代码在同目录的两个 `.mlog` 文件中：基础版和优化版。

## 接口

- 链接建筑：无。
- `un1`…`un6`：六个持久槽，各自保存一个单位引用。
- `unFlag`：由处理器坐标生成的归属编号，`floor(@thisx) * 1000 + floor(@thisy) + 2`。末尾加 2 避开 0 与 1（以及小于 1 的近零标记区间），也保证归属编号落在 `> 1` 的闸门之上。
- `unType`：单位类型，首次绑定时从 `@type` 读出。
- `ts`：当前槽索引，每轮加 1 并对 6 取模。
- `counter`：由 `ts` 算出的偏移量。
- `initial`：初始化守卫。
- 优化版另有 `addUnit`：控制偏移多加 1 还是不加。

## 核心流程

1. 首轮 `initial` 为假：算出 `unFlag`（含 `+2`），`ubind @poly` 直到读到非零的 `@type` 存进 `unType`。
2. 之后每轮 `ts` 加 1 对 6 取模，得到当前槽索引。
3. `counter` 等于索引乘以每条 case 的指令步长。
4. `op add @counter @counter counter` 把指令指针往后推，落到该槽对应的 case。
5. case 里 `ubind unN` 绑定已有引用，跳到控制区。
6. 控制区检查 `@dead`、`flag == unFlag`、`@controlled == @ctrlProcessor` 和 `@controller == @this`，都通过才 `ucontrol move`。
7. 任一失败跳到补员区：重新 `ubind unType` 找候选，跳过 `@controlled > 1`（玩家、编队）的单位，再跳过 `flag` 不为 0（容差之外）的单位；写入 `unFlag` 后，基础版靠一次 `@counter` 偏移落进对应的 `set unN @unit`，优化版设置 `addUnit` 为假、下一轮先把新单位写进槽。补员区找不到候选就结束本轮，不会对被玩家或他人接管的单位执行控制、清 `flag` 或 `unbind`。

## @counter 偏移怎么算

`@counter` 是处理器的指令指针，对它做加法等于跳过若干条指令。基础版的三行核心代码：

```text
op mod ts ts 6
op mul counter ts 2
op add @counter @counter counter
```

乘 2 是因为每条 case 的步长占两条指令：一条 `ubind`，一条跳出。索引 0 跳过 0 条落到 `ubind un1`，索引 1 跳过 2 条落到 `ubind un2`，索引 5 跳过 10 条落到 `ubind un6`。最后一个槽 `un6` 没有跳出指令，`ubind un6` 后自然落入控制区；因为最大索引是 5、偏移最大为 10，不会越过控制区。

`jump L25 always un false` 里的 `always` 是无条件跳转，不评估条件；`un false` 是 `jump` 固定需要的两个占位参数，不写满会让后面的槽错位。

## 优化版：每条 case 三条指令

优化版把「写入新单位」和「绑定已有单位」合并进同一个 case 块。前五个槽每条 case 是 `set unN @unit` / `ubind unN` / `jump L32` 三条；最后一个槽 `un6` 只有 `set un6 @unit` / `ubind un6` 两条，执行完自然落到下一行的控制区。偏移仍按每槽三条的步长计算：`ts = 5` 时假分支偏移 15 落到 `set un6`，真分支偏移 16 落到 `ubind un6`，不会越过控制区。

| 槽索引 | `addUnit` | 偏移 | 落点 |
|---|---|---|---|
| 0 | 假 | 0 | `set un1`，写入新单位 |
| 0 | 真 | 1 | `ubind un1`，绑定已有单位 |
| 1 | 假 | 3 | `set un2` |
| 1 | 真 | 4 | `ubind un2` |
| 5 | 假 | 15 | `set un6` |
| 5 | 真 | 16 | `ubind un6` |

`addUnit` 的状态流转：初始化为真但槽是空的，首次绑定失败进入补员；补员成功后设为假，下一轮先把新单位写进槽；正常控制时保持真，跳过写入直接绑定已有引用；单位死亡、归属或控制状态复检失败进入补员时，补员成功会再次设为假，补员失败则经 `L38` 置回真，避免把失败时残留的 `@unit` 写进别的槽。

## 代价

`@counter` 偏移和代码布局绑死。在 case 块中间插入一条指令，所有偏移都要重算。这是当前正例改用标签分派的原因。

优化版比基础版短，但偏移同样依赖布局。

## 限制

- 两个版本都是社区原始版本的转录，用行号跳转写成，未在真机验证；这里只做了源码核对与 token、枚举和标签校验。行号已转成标签，标签名保留原行号。
- 代码含原作者的 `print` 说明文字和注释性常量，不代表当前推荐写法。
- 归属编号已改为按处理器坐标计算并 `+ 2`：`floor(@thisx) * 1000 + floor(@thisy) + 2`，避开 0、1 和近零标记区间。
- 两个版本的控制区都复检 `@controlled == @ctrlProcessor` 与 `@controller == @this`；复检失败只进入补员或结束本轮，不 `unbind` 已被他人接管的单位。
