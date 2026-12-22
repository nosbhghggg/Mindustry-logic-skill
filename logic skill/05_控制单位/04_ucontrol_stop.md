---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 04 - ucontrol stop（停止移动与作业）

## 导出格式

```text
ucontrol stop 0 0 0 0 0
```

共 7 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| p1～p5 | 未使用，填 `0` |

## 行为

- 把 LogicAI 的移动控制模式设为 `stop`，不再产生逻辑移动速度。
- 立即把单位采矿目标设为 `null`，并清空建造队列。
- LogicAI 处于 `stop` 模式时，后续更新也会持续清空建造队列，阻止旧建造计划继续执行。

## 必要注意事项

- **`stop` 不是“停止单位一切行为”**。它不会清零已有速度，也不会重置瞄准目标、开火开关、`boost` 状态、携带物品或载荷；单位可能因惯性继续滑行，仍可能按此前的瞄准设置开火。
- 若还要停止逻辑开火，应另行用 `target` 或 `targetp` 将 `shoot` 设为 `0`；若要恢复默认 AI，应使用 `unbind`。
- 会触发逻辑控制状态并刷新约 10 秒控制计时器。首次接管单位时也会清理其旧采矿与建造状态。
- 普通处理器受 `logicUnitControl`、队伍和控制器可接管性限制；玩家正在控制的单位不能被 stop 接管。
