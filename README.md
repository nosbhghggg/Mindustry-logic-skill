# Mindustry Logic Skill

面向 AI 与玩家的 Mindustry Logic 汇编参考资料，包含单位控制、基础指令、建筑 IO 和实战案例。AI 从 `SKILL.md` 进入。

> **注意**：本技能文档需要配合 [Mindustry 游戏源码](https://github.com/Anuken/Mindustry) 一起使用

## 目录

```text
logic skill/
├─ 00_基础/          运行环境、编写与验证规范
│  ├─ 01_机制/       帧差、多人同步
│  └─ 02_模式/       counter 伪列表
├─ 01_控制程序/      noop、wait、stop、end、jump
├─ 02_操作/          set、op、select、lookup、packcolor、unpackcolor
├─ 03_输入输出/      read、write、draw、print、printchar、format
├─ 04_控制方块/      getlink、control、radar、sensor、drawflush、printflush
├─ 05_控制单位/      ubind、ucontrol 及各子指令、uradar、ulocate
│  ├─ 0_专题/        单位控制绑定规范等专题
│  └─ 1_专题案例/    可运行案例（Markdown + 配套 .mlog）
└─ 06_世界/          setrate、getblock、setblock、spawn、bullet、message、sync 等世界指令
schema/v160.5.json   指令与枚举 schema
scripts/             validate_skill.py、lint_mlog.py、extract_schema.py、test_lint.py
```
