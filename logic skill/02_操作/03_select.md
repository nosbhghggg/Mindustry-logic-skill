---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 03 - select（条件选择）

## 导出格式

```text
select <result> <op> <comp0> <comp1> <a> <b>
```

共 7 个 token。语义是：`comp0` 与 `comp1` 按 `op` 比较，成立取 `a`，不成立取 `b`，结果写入 `result`。即使 `op` 为 `always`，两个比较槽和两个候选槽也都保留，`always` 只忽略比较操作数。

## 参数

| 参数 | 说明 |
|---|---|
| result | 输出变量；写成常量时整条静默无效 |
| op | `equal`、`notEqual`、`lessThan`、`lessThanEq`、`greaterThan`、`greaterThanEq`、`strictEqual`、`always` |
| comp0、comp1 | 条件比较输入 |
| a、b | 条件为真 / 假时选择的值，可以是数字、字符串或对象 |

## 行为

- 条件测试与 `jump` 共用同一套判断：数字 `equal` 的容差是 `< 0.000001`；`strictEqual` 要求类型一致且精确相等；双方都是对象时 `equal`/`notEqual` 比较对象；其他数值条件按数值取值，非空对象为 1，`null` 为 0；`always` 恒真，始终选 `a`。
- 结果用**复制赋值**写入，因此可以返回数字、字符串、单位、建筑或内容引用，不局限于数字。这一点与 `op` 不同：`op` 只写数值结果，还会把非有限结果转成 `null`。
- 一条 `select` 相当于“判断 + 二选一赋值”，比 `jump` 加两条 `set` 少占指令位置，也不会打乱顺序执行。

## 必要注意事项

- 不要用 `op` 代替对象选择。要在两个单位引用之间挑一个，只能用 `select`（或 `jump` 分支），`op` 会把对象压成数字。
- 常见用法：把条件写成“当前血量低于阈值”，真值填危险提示文本、假值填安全提示文本，就得到随状态变化的字符串；把条件写成“主单位不为空”，真值填主单位、假值填备用单位，就得到一条容错的单位选择；`op` 填 `always` 时它就是一次无条件复制，可用来统一两条分支的出口。
- 条件不成立时取的是最后一个槽 `b`，所以兜底值放最后。两个候选写反不会报错，只会安静地给出相反结果。
- 判断空值要用 `strictEqual` 与 `null` 比较；用 `equal` 时对象会被折成 1/0，容易和数字条件混淆。