---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 21 - setmarker（改写地图标记）

## 导出格式

```text
setmarker <type> <id> <p1> <p2> <p3>
```

共 6 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| type | `LMarkerControl` 枚举值，区分大小写；`endPos`、`flushText` 这类驼峰名不能写成全小写 |
| id | 标记 ID，`numi()` 截断为整数；标记必须由 `makemarker` 创建或来自 `state.markers` 已有条目，地图编辑器挂在目标上的标记（`MapObjective.markers`）不在其中，无法用 `setmarker` 控制 |
| p1、p2、p3 | 含义由 type 决定，见下表；未用到的槽位可按“空槽规则”填 `null` |

## type 与槽位

| type | 槽位 | 含义与单位 | 适用标记 |
|---|---|---|---|
| `remove` | — | 删除该 id 的标记 | 任意 |
| `world` | p1 | 非 0 = 在世界中绘制 | 任意 |
| `minimap` | p1 | 非 0 = 在小地图中绘制 | 任意 |
| `light` | p1 | 非 0 = 作为光源参与光照 | 任意 |
| `autoscale` | p1 | 非 0 = 尺寸跟随缩放 | 任意 |
| `drawLayer` | p1 | `Layer` 常量的浮点值（编辑器里可直接从列表选） | 任意 |
| `pos` | p1=x、p2=y | 主位置，**tile** 坐标 | 所有 `point`/`shape`/`shapeText`/`text`/`line`/`texture`/`light`；`quad` 也认 `pos`，但写的是第一个顶点且有笔误（见注意事项） |
| `endPos` | p1=x、p2=y | 线段终点，**tile** 坐标 | `line` |
| `posi` | p1=索引、p2=x、p3=y | 改第 index 个顶点，**tile** 坐标 | `line`（0=起点、1=终点，其余索引写进临时变量后丢弃）、`quad`（0..3） |
| `uvi` | p1=索引、p2=u、p3=v | 改第 index 个顶点的 UV；headless 下无操作 | `quad` |
| `colori` | p1=索引、p2=打包色 | 改单个顶点颜色 | `line`（0/1）、`quad`（0..3） |
| `color` | p1 | `packcolor` 结果或 `%rrggbb` | `point`、`shape`、`shapeText`、`line`（两端同色）、`texture`、`light`、`quad`（四角同色） |
| `radius` | p1 | `point`、`light` 为**tile**；`shape`、`shapeText` 为**世界像素**（8 = 1 格） | `point`、`light`、`shape`、`shapeText` |
| `stroke` | p1 | 线宽，世界像素；`point` 的线宽还会再乘界面缩放 | `point`、`shape`、`line` |
| `outline` | p1 | 非 0 = 有描边 | `shape`、`line`（独立字段）；`text`、`shapeText`（改写标签标志位） |
| `rotation` | p1 | 角度（度） | `shape`、`shapeText`、`texture` |
| `shape` | p1=边数、p2=是否填充、p3=是否描边 | 边数会被上限夹住（`shape` 200、`shapeText` 300） | `shape`（三槽全认）、`shapeText`（只认 p1） |
| `arc` | p1=起始角、p2=结束角 | 度，相对 `rotation` 叠加 | `shape` |
| `flushText` | p1=是否按本地化键解析 | 取走当前 `print` 缓存作为标记文本，并清空缓存 | `text`、`shapeText` |
| `fontSize` | p1 | 字号倍数（绘制时 ×缩放）；填 0 则该标记的文字不再绘制 | `text`、`shapeText` |
| `textHeight` | p1 | 文字相对形状顶部的偏移，世界像素 | `shapeText` |
| `textAlign` | p1 | arc `Align` 位：center=1、top=2、bottom=4、left=8、right=16，可相加组合 | `text`、`shapeText` |
| `lineAlign` | p1 | 同上，控制多行之间的对齐 | `text`、`shapeText` |
| `labelFlags` | p1=背景底板、p2=描边 | 非 0 开启对应位 | `text`、`shapeText` |
| `texture` | p1=来源选择、p2=对象 | p1 非 0：取走 `print` 缓存里的贴图名；p1 为 0：直接用 p2 的对象（贴图名、内容引用、已链接的显示屏或画布；其余一律解析成 error 图） | `texture`、`quad` |
| `textureSize` | p1=宽、p2=高 | **tile**；填 0 表示用贴图原始尺寸 | `texture` |

## 行为

- `id` 查不到标记时直接 `return`，整条静默无效（`remove` 不检查存在性，删不存在的 id 也无副作用）。
- `flushText` 与 `texture`（p1 非 0）会**清空处理器的 print 缓存**，与 `message`、`printflush` 用的是同一个缓冲区。
- `flushText` 的 p1 为真时：文本以 `@` 开头则查地图语言表与游戏语言包（手机端先试键名加 `.mobile` 后缀，再回落原键）；随后无论是否 `@` 开头都会经 `UI.formatIcons` 解析 `:icon-name:` 图标。p1 为假时原样显示。
- 其余 type 走 `marker.control(type, p1.numOrNan(), p2.numOrNan(), p3.numOrNan())`。
- 没有 `net.client()` 守卫：世界处理器在每个对等端本地执行，标记属性也是各端本地修改。

## 空槽规则

- 三个参数都是普通数值槽，写 `null`（或引用未赋值变量）会得到 NaN，该槽被跳过。
- 标记子类逐槽判断，所以用 `posi` 改顶点时把 y 槽填 `null`，就只改 x 不碰 y——这是有用的写法，不是错误。
- 例外：`world`/`minimap`/`light`/`autoscale`/`drawLayer` 只由基类处理，而基类开头是 `if(Double.isNaN(p1)) return;`，p1 填 `null` 等于整条不动作。
- `labelFlags` 的 p2 用 `null` 表示“保留原描边设置”，用 `0` 表示“显式关闭描边”，两者不同。

## 必要注意事项

- 单位不统一是最大坑：位置类槽位（`pos`/`endPos`/`posi`/`textureSize`）和 `point`、`light` 的 `radius` 是 tile 口径，`shape`/`shapeText` 的 `radius`、各 `stroke`、`fontSize`/`textHeight` 是世界像素口径。同一个数字换个标记类型，视觉尺寸差 8 倍。
- `quad` 没有独立的“主位置”：它的 `pos` 分支直接写顶点数组，而且源码在设置 y 的那一行又用了 p1，于是前两个坐标拿到的是同一个 x 值。要给 `quad` 摆顶点请用 `posi`。
- `text` 不吃 `color`；`shapeText` 的 `color` 只染形状，文字颜色由 `labelFlags`/`outline` 决定的标签样式给出。
- 边数、字号这类数值会被源码夹取或特殊处理（`fontSize` 为 0 直接跳过绘制），把数字调没显示时先怀疑这类阈值。
- `type` 写成不存在的枚举值只会让这一条语句变成灰色积木（InvalidStatement），后续语句仍正常解析。
- 想改位置以外的所有外观，都要在 `makemarker` 之后补 `setmarker`；`makemarker` 只写位置。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
