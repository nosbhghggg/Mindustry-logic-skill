---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 22 - makemarker（创建地图标记）

## 导出格式

```text
makemarker <type> <id> <x> <y> <replace>
```

共 6 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| type | 标记类型名，普通字符串槽；只认源码注册表里的名字，大小写敏感 |
| id | 标记 ID，`numi()` 截断为整数，后续用 `setmarker` 靠它定位 |
| x、y | 位置，**tile** 坐标 |
| replace | 非 0 = id 已存在时覆盖成新的空标记；0 = id 已存在时整条什么都不做 |

## 可用类型名

| 名称 | 显示内容 | 说明 |
|---|---|---|
| `point` / `Point` | 脉动圆环 | 默认半径 5 格、线宽 11、红色 `f25555`；小地图标记也用它 |
| `shape` / `Shape` | 多边形/扇形 | 默认 4 边、半径 8 世界像素、描边开启、颜色 `ffd37f` |
| `shapeText` / `ShapeText` | 形状 + 上方文字 | 默认 4 边、半径 6、文字偏移 7；初装文字是 `frog`，要用 `flushText` 覆盖 |
| `text` / `Text` | 纯文字 | 初装文字是 `uwu`，要用 `flushText` 覆盖；字号 0 会让文字不绘制 |
| `line` / `Line` | 两点连线 | 默认终点 (0,0)，要立刻用 `endPos` 补，否则是一条从标记点指回原点的线 |
| `texture` / `Texture` | 贴图 | 初装贴图名是 `white`（于是显示一块白方块），尺寸为 0 表示按贴图原始大小；要显示真正的内容得再补一次 `setmarker texture` |
| `quad` / `Quad` | 四边形贴图 | 初装时 4 个顶点坐标与 UV 全为 0（退化不可见）；主颜色默认不透明白色，混合色默认 alpha=0（不混合）。只设 `posi`/`uvi` 就是不透明白色贴图，`colori` 不是必需 |
| `light` / `Light` | 单点光源 | 默认半径 5 格、颜色 `ffd37f`；只在有光照的地图上可见 |
| `minimap` / `Minimap` | 同 `point` | 历史遗留别名，指向 `PointMarker` |

同名的大小写两种写法都能解析（注册时同时放了原始类名和首字母小写的名字），全小写多段名不行：`shapeText`、`ShapeText` 有效，`shapetext` 无效。

## 行为

- 类型名查不到 → 静默不创建，不报错。
- `state.markers.size()` 达到 **20000** 时，外层条件先拦住整个分支，静默不创建（即使 `replace` 为真且 id 已存在也不会创建/替换）；必须先 `remove` 腾出额度。
- `replace` 为假且 id 已存在 → 连位置都不改，旧标记保持原样；这是保护已有标记属性的写法。
- `replace` 为真且 id 已存在 → 旧的标记对象被同 id 的**全新空标记**替换，之前设置的文字、颜色、描边全部丢失。
- 创建成功时只写入位置（内部就是一次 `pos` 控制），其余属性用类的默认值；`quad` 的这次 `pos` 只落到第一个顶点且带源码笔误，位置请用 `posi` 重摆。
- 所有标记的公共默认值：世界绘制开启、小地图关闭、光照关闭、不跟随缩放、绘制层为 `Layer.overlayUI`。
- 没有 `net.client()` 守卫，也不额外发包：标记在各对等端本地创建，所以每个端都要执行到同一条指令才会人人可见。

## 必要注意事项

- `makemarker` 只给位置，外观全要靠 `setmarker`；先创建后设置，顺序反过来等于把设置丢进不存在的 id（`setmarker` 对不存在的 id 静默无效）。
- `replace` 为 0 且 id 已存在时整条指令是空操作，连位置也不会更新；要移动已有标记用 `setmarker pos`，只有想丢弃旧属性重建才用 `replace 1`。
- 20000 只统计 `state.markers`（世界处理器标记），不含地图编辑器挂在目标上的 `MapObjective.markers`；切换/重置 GameState、开新游戏或 sector capture 会清空 `state.markers`，只有同一局长期大量创建才需要 `setmarker remove` 回收。
- 用浮点数当 id 会被截断（`40.9` 和 `40` 是同一个标记）；把 id 编成有含义的整数段（如 1000 起）比用坐标 hash 更好维护。
- 这三类的初装默认不可直接使用：`quad` 因顶点坐标为 0 而不可见（不是透明），`line` 默认终点 (0,0) 指向地图原点，`texture` 默认 `white` 显示白方块；创建后要补齐对应控制参数才有正确外观。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
