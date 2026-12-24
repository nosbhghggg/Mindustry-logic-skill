---
mindustry: "160.5"
kind: instruction
checks: [source]
gameVerified: false
---
# 13 - effect（播放特效）

## 导出格式

```text
effect <type> <x> <y> <sizerot> <color> <data>
```

共 7 个 token。

## 参数

| 参数 | 说明 |
|---|---|
| type | `LogicFx` 表里的**裸名字符串**，如 `explosion`、`warn`，不加 `@`，大小写敏感 |
| x、y | tile 坐标，经 `World.unconv()` 转换 |
| sizerot | 总是作为 `Effect.at` 的 rotation 参数传入。带 `rotate` 标记的条目按角度（度）解释且不受上限；无 `rotate` 标记时取 `Math.min(sizerot, 1000)`。带 `size` 标记的条目把它当尺寸用 |
| color | 打包颜色，用 `%rrggbb`、`%rrggbbaa`、`%[名称]` 或 `packcolor` 的结果；只有带 `color` 标记的条目会用到 |
| data | 对象参数，只有 `blockFall` 使用（传方块对象，如 `@router`）；其余填 `0`/`null` |

## 可用 type

内置共 33 个（mod 可通过 `LogicFx.add` 追加）：

| 分组 | 名称 |
|---|---|
| 提示与生成 | `warn`、`cross`、`spawn`、`bubble` |
| 方块相关 | `blockFall`（需要 `data`）、`placeBlock`、`placeBlockSpark`、`breakBlock`、`breakProp`、`lightBlock` |
| 射击与烟雾 | `shootSmall`、`shootBig`、`smokeSmall`、`smokeBig`、`smokeColor`、`smokeSquare`、`smokeSquareBig`、`smokeCloud`、`smokePuff`、`vapor`、`trail` |
| 火花与命中 | `hit`、`hitSquare`、`spark`、`sparkBig`、`sparkShoot`、`sparkShootBig`、`sparkExplosion` |
| 爆炸与波 | `explosion`、`crossExplosion`、`wave`、`drill`、`drillBig` |

其中标 `rotate` 的（按角度解释 `sizerot`）：`shootSmall`、`shootBig`、`smokeSmall`、`smokeBig`、`smokeColor`、`smokeSquare`、`smokeSquareBig`、`sparkShoot`、`sparkShootBig`。
标 `size` 的（按尺寸解释）：`placeBlock`、`placeBlockSpark`、`breakBlock`、`trail`、`breakProp`、`lightBlock`、`explosion`、`crossExplosion`、`wave`。`blockFall` 没有 `size` 标记，不把 `sizerot` 当尺寸。
标 `color` 的：`trail`、`breakProp`、`smokeCloud`、`vapor`、`hit`、`hitSquare`、`shootSmall`、`shootBig`、`smokeColor`、`smokeSquare`、`smokeSquareBig`、`spark`、`sparkBig`、`sparkShoot`、`sparkShootBig`、`drill`、`drillBig`、`lightBlock`、`smokePuff`、`sparkExplosion`、`crossExplosion`、`wave`。

## 行为

- 名字在 `LogicFx` 表里查不到时 `type` 为 null，整条静默跳过，不报错。
- 生效时调用 `effect.at(unconv(x), unconv(y), rot, color, data)`（`rot` 为按 `rotate` 标记与 1000 上限处理后的 `sizerot`），是一次性的视觉播放，不产生实体、不造成伤害。

## 必要注意事项

- 这是**纯本地视觉**：`Effect.at()` 只在非 `headless`、玩家开启特效、且位置落在相机范围内时才真正创建。专用服务器上什么都没有；每个执行到该指令的客户端各播一次，不经过网络同步。
- 玩家可以在设置里关闭特效；不要用它传达必要信息，必要信息用 `message` 或显示屏。
- 别把名字写成内容引用（如 `@exploShockwave`）：那是查表查不到的写法，指令会静默失效。
- `sizerot` 总是作为 `Effect.at` 的 rotation 参数传入：`rotate` 标记只决定是否跳过 1000 上限（并按角度解释），无 `rotate` 标记则取 `Math.min(sizerot, 1000)`；`size` 标记仅表示该条目把它当尺寸用。无 `size`/`rotate` 标记的内置条目（如 `smokePuff`、`drill`、`bubble`）不读取它。
- `blockFall` 条目是 `EffectEntry(Fx.blockCrash).data(Block.class).bounds(100f)`，没有 `size` 标记；它只读取 `data` 传来的 `Block` 对象，不使用 `sizerot`。
- 尺寸上限 1000 是源码里为防卡顿设的硬夹取（部分爆炸类特效的尺寸会放大开销），无 `rotate` 标记时写更大的数字会被截到 1000。
- 世界处理器指令在普通处理器上会被解析成灰色积木（InvalidStatement），本指令要求 `privileged`。
