---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 11 - ucontrol targetp（瞄准对象）

## 导出格式

```text
ucontrol targetp unit shoot 0 0 0
```

共 7 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| unit | 目标对象引用；必须是实现了 `Teamc` 的对象，单位或建筑均可 |
| shoot | `0` 为不请求射击，非 `0` 为请求瞄准并射击 |
| p3～p5 | 未使用，填 `0` |

## 行为

- 把瞄准模式设为 `targetp`，将对象保存为 `mainTarget`；对象不是 `Teamc` 时保存 `null`。
- LogicAI 的武器目标查询持续返回这个对象，因此目标移动后，武器会根据其位置更新瞄准，并使用武器弹道预测计算提前量。
- `shoot` 非 `0` 且目标处于武器实际射程内时，AI 可控武器会请求转向和开火。
- 不改变移动控制模式。

## 必要注意事项

- 设置主目标时**没有队伍过滤**：己方、敌方单位或建筑都可作为 `Teamc` 目标。不要指望 `targetp` 自动排除友军；实际弹道伤害仍由武器和子弹规则决定。
- `shoot = 0` 会抑制 AI 武器旋转请求与开火，虽然对象引用仍保留。目标为 `null` 时没有可瞄准对象。
- 与 `target` 的区别是目标为动态对象而非固定坐标。目标引用可来自 `uradar`、`ulocate`、`getBlock` 或其他对象变量。
- 会触发逻辑控制状态并刷新约 10 秒控制计时器；普通处理器仍受规则、队伍和控制器限制。
