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
- 同时把常量 `@ipt` 写成修改后的值，后续 `sensor` 读 `@ipt` 得到的是新速率。
- `exec.build` 为空（不在逻辑方块上执行）时整条无效。
- 指令里没有 `net.client()` 与 `headless` 守卫，属于“各端本地执行”一类：每个对等端改的是自己那份建筑的 `ipt`，而 `ipt` 随建筑数据保存与同步，所以各端最终会收敛到同一个速率。

## 必要注意事项

- `setrate` 属于控制程序分类（`LCategory.control`）且没有覆写 `privileged()`，**普通处理器也能使用**；它不是世界处理器专属指令。
- 普通处理器只能降速不能提速：填 `100` 会被夹回方块自身的 ipt。世界处理器才可能把速率提到 1000。
- 每帧累积的执行点数仍有 `maxInstructionScale * ipt`（默认 5 倍）上限，提高速率不会让停滞后的一次执行补齐海量指令。
- 只改变本处理器的 ipt，不改变链接范围、`wait` 的让出行为或其他处理器的速率。
- `ipt` 是建筑的序列化字段（随存档和联机状态保存恢复），速率修改不会被重新加载抹掉；但常量 `@ipt` 在汇编时固定写入方块的 `instructionsPerTick`，处理器程序重建后 `@ipt` 可能回到方块默认值而实际执行速率仍是 `setrate` 的结果。需要 `@ipt` 与实际一致时，重新执行一次 `setrate`。
