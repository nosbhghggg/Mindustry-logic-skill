---
mindustry: "160.5"
kind: topic
checks: [source]
gameVerified: false
---

# 01 - counter 伪列表

用 `@counter` 当索引用，把「第几个槽」编进指令指针，等于手写一张跳转表。它不存对象，只存索引；真正的单位引用仍放在普通变量里。

## 1. `@counter` 的三条事实

- `@counter` 是可读写的普通变量（`LAssembler` 注册，`isobj = false`），`set` 与 `op` 都能写它。
- 执行循环在每条指令**执行前**先自增：`runOnce` 越界检查后执行 `instructions[(int)(counter.numval++)].run(this)`。因此指令里读到的 `@counter` 是**下一条**指令的索引。
- 越界（小于 0 或大于等于指令总数）时，下一次 `runOnce` 会把 counter 归零。`end` 就是把 counter 设成指令总数，从而回到开头。

把偏移加到 `@counter` 上，效果就是：从下一条指令起，跳过偏移那么多条。

## 2. 伪列表怎么工作

设槽数为 N、每个槽块固定占 K 条指令：

1. 轮转索引 `ts` 对 N 取模；
2. 偏移 = `ts * K`；
3. 把偏移加到 `@counter`，直接落到第 `ts` 个槽的入口。

以 6 槽、每槽 2 条为例：

| ts | 偏移 | 落到的第一条 |
|---:|---:|---|
| 0 | 0 | 槽 1 的 `ubind` |
| 1 | 2 | 槽 2 的 `ubind` |
| 2 | 4 | 槽 3 的 `ubind` |

## 3. 最小骨架

```text
op add ts ts 1
op mod ts ts 6
op mul offset ts 2
op add @counter @counter offset
ubind un1
jump check always un false
ubind un2
jump check always un false
ubind un3
jump check always un false
ubind un4
jump check always un false
ubind un5
jump check always un false
ubind un6
check:
    end
```

每个槽两条：一条 `ubind`，一条跳回共用检查段。最后一个槽省掉那条跳转，顺序执行正好穿进检查段——所以乘数 K 是 2。

## 4. 死穴：布局一动就错位

偏移靠「每个槽块恰好 K 条指令」这个约定。**在任何槽块里插入或删除一条指令，后面所有槽的偏移全部错位**，而且不会报错，只会安静地跳到别的槽上。

- 加槽：槽数、取模的模、K 三处一起改。
- 想给某个槽加逻辑：要么整块等长补齐，要么改用别的存储方式。
- 不要硬编码行号当偏移；偏移应当由 `ts * K` 算出来。

## 5. 什么时候用

- 槽数固定、布局稳定，并且需要省指令。
- 每个槽块天然等长（例如每槽都是「绑定 + 跳转」两条）。

不要用于：槽数会变、槽块长度不一、或需要按名字查找的场合。

## 6. 与其他存储方式对比

| 方式 | 索引 | 存对象 | 适用 |
|---|---|---|---|
| 普通变量 | 变量名 | 能 | 槽数固定、代码内直接引用 |
| 处理器变量空间 | 字符串键 | 能 | 名称和内容天然对应，按名字查 |
| 内存 Cell / Bank | 整数地址 | 能 | 槽数多、按编号遍历 |
| `@counter` 伪列表 | 指令偏移 | 不存对象，只存索引 | 槽数固定且布局稳定 |
