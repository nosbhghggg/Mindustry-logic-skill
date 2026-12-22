---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 03 - ucontrol idle（停止逻辑移动）

## 导出格式

```text
ucontrol idle 0 0 0 0 0
```

共 7 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| p1～p5 | 未使用，填 `0` |

## 行为

- 把 LogicAI 的移动控制模式设为 `idle`。LogicAI 没有针对 `idle` 的移动分支，因此不会继续产生 `move`、`approach`、`pathfind` 等逻辑移动速度。
- `idle` 本身不清除采矿目标，也不清空建造队列；采矿和建造子系统仍可继续处理已有目标。
- 指令只设置控制模式，执行后处理器立即继续运行，不等待单位停稳。

## 必要注意事项

- **`idle` 不是恢复默认 AI**。单位仍由 LogicAI 控制；要恢复单位类型默认控制器，应使用 `ucontrol unbind`。
- 会触发逻辑控制状态：把允许接管的单位切换为 LogicAI，并把控制计时器刷新为约 10 秒。首次从其他 AI 接管时会清空旧采矿目标和建造队列；这与后续单独执行 `idle` 不清除目标是两个不同阶段。
- 与 `stop` 的区别是：`stop` 会主动清除采矿目标和建造队列，而 `idle` 不会。两者都不会单独重置之前设置的瞄准、开火或 `boost` 状态。
- 普通处理器仍受 `logicUnitControl` 规则、队伍和单位控制器可接管性限制；玩家正在控制的单位不能借此进入 LogicAI。
