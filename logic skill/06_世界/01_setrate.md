---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 01 - setrate（修改处理器执行速率）

## 导出格式

```text
setrate <amount>
```

共 2 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| amount | 期望的每 tick 指令数，经 `numi()` 截断为整数 |

## 行为

- 把当前处理器 `exec.build.ipt` 设为 `Mathf.clamp(amount, 1, 上限)`。
- 上限取决于处理器自身：世界处理器取 `maxInstructionsPerTick`（1000），普通处理器取 `block.instructionsPerTick`（微型 2、逻辑 8、超级 25）。
- 直接改当前处理器的 `exec.build.ipt` 与执行器变量 `@ipt`；之后在表达式或变量引用中读 `@ipt` 得到新速率。`@ipt` 是数字变量而非可感测对象，`sensor` 不能读它。
- `exec.build` 为空（不在逻辑方块上执行）时整条无效。
- 指令里没有 `net.client()` 与 `headless` 守卫，属于“各端本地执行”一类：每个对等端改的是自己那份建筑的 `ipt`，而 `ipt` 随建筑数据保存与同步，所以各端最终会收敛到同一个速率。

## 必要注意事项

- `setrate` 属于控制程序分类（`LCategory.control`）且没有覆写 `privileged()`，**普通处理器也能使用**；它不是世界处理器专属指令。
- 普通处理器只能降速不能提速：填 `100` 会被夹回方块自身的 ipt。世界处理器才可能把速率提到 1000。
- 每帧累积的执行点数仍有 `maxInstructionScale * ipt`（默认 5 倍）上限，提高速率不会让停滞后的一次执行补齐海量指令。
- 只改变本处理器的 ipt，不改变链接范围、`wait` 的让出行为或其他处理器的速率。
- `ipt` 是建筑的序列化字段（随存档和联机状态保存恢复），速率修改不会被重新加载抹掉。重新汇编（`updateCode`）时虽然先按方块的 `instructionsPerTick` 写入 `@ipt`，随后 `executor.load` 会用当前 `build.ipt` 覆盖它；`setrate` 同时更新了 `build.ipt` 和执行器里的 `@ipt`，所以重建后 `@ipt` 仍等于当前实际速率。
