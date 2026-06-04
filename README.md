# Air Combat（雷霆战机）

> 2D 竖版射击游戏 | Python + Pygame | 单人闯关

---

## 游戏简介

《雷霆战机》是一款经典的 2D 竖版卷轴射击游戏（STG）。玩家操控战机在星空中抵御不断来袭的敌机，通过击败 Boss 解锁更强的武器等级，在弹幕中生存并冲击最高分。

### 特色

- **三种难度**：简单 / 普通 / 困难，Boss 数量和强度递增
- **武器升级**：击败 Boss 提升火力等级（Lv1 → Lv3），子弹数量增加
- **主动技能**：火力强化（J 键）和能量护盾（K 键），带冷却机制
- **三种敌人**：侦察兵（高速冲撞）、射手（远程攻击）、坦克（高血量）
- **三种 Boss**：小型 / 中型 / 大型，各自拥有独特技能组合
- **Boss 狂暴**：血量低于 30% 时速度和技能频率提升
- **皮肤系统**：蓝 / 红 / 紫三种战机皮肤，可自由切换
- **本地排行榜**：记录最高 5 条分数记录

---

## 运行方式

### 环境要求

- Python 3.12+
- Pygame 2.6+

### 安装依赖

```bash
pip install pygame
```

### 启动游戏

```bash
python main.py
```

> 项目已包含 `.venv` 虚拟环境，可直接使用：
> ```bash
> .venv\Scripts\python main.py
> ```

---

## 操作说明

| 按键 | 功能 |
|------|------|
| `W` `A` `S` `D` / 方向键 | 移动战机 |
| `J` | 火力强化（2x 射速，持续 6s，冷却 20s） |
| `K` | 能量护盾（吸收 100 伤害，持续 10s，冷却 20s） |
| `ESC` | 暂停 / 返回菜单 |
| `Enter` | 确认 / 开始游戏 |
| 方向键 `←` `→` | 皮肤界面切换皮肤 |
| 鼠标 | 所有按钮均可点击 |

---

## Boss 技能一览

| Boss | 生命值 | 分数 | 技能 |
|------|--------|------|------|
| 小型 Boss | 1000 | 1000 | 三连射、冲锋撞击 |
| 中型 Boss | 2500 | 3000 | 扇形弹幕、**十字激光** |
| 大型 Boss | 5000 | 8000 | 扇形弹幕、追踪导弹 |

> Boss 血量低于 **30%** 时进入狂暴状态，速度 ×1.2，技能间隔 ×0.7。

---

## 武器升级

| 等级 | 子弹数 | 解锁条件 |
|------|--------|----------|
| Lv1 | 1 | 初始 |
| Lv2 | 2 | 击败 1 个 Boss |
| Lv3 | 3 | 击败 2 个 Boss |

---

## 项目结构

```
fj_proj/
├── main.py                     # 入口点
├── README.md
├── game.md                     # 游戏设计文档
├── game_data.md                # 数值数据表
├── architecture.md             # 架构设计文档
│
├── assets/
│   ├── images/
│   │   ├── player/             # 玩家战机图片
│   │   ├── enemies/            # 敌人图片
│   │   ├── bosses/             # Boss 图片
│   │   ├── bullets/            # 子弹图片
│   │   ├── effects/            # 特效图片（爆炸、激光等）
│   │   ├── backgrounds/        # 背景图片
│   │   └── skins/              # 皮肤图片
│   ├── sounds/                 # 音效与背景音乐 (.ogg)
│   └── fonts/                  # 字体文件
│
├── data/
│   ├── ranking.json            # 排行榜数据
│   └── player_config.json      # 玩家皮肤配置
│
└── src/
    ├── core/                   # 核心框架
    │   ├── game.py             # 主循环 & 场景管理
    │   ├── settings.py         # 全局常量 / 配置
    │   └── resource_manager.py # 资源加载器（单例）
    │
    ├── scenes/                 # 场景（状态机）
    │   ├── menu_scene.py       # 主菜单
    │   ├── difficulty_scene.py # 难度选择
    │   ├── skin_scene.py       # 皮肤仓库
    │   ├── ranking_scene.py    # 排行榜
    │   ├── help_scene.py       # 操作说明
    │   ├── game_scene.py       # 核心战斗场景
    │   ├── pause_scene.py      # 暂停菜单
    │   └── gameover_scene.py   # 结算界面
    │
    ├── entities/               # 游戏实体
    │   ├── player.py           # 玩家战机
    │   ├── enemy.py            # 敌人
    │   ├── boss.py             # Boss
    │   ├── bullet.py           # 子弹
    │   └── explosion.py        # 爆炸特效
    │
    ├── systems/                # 游戏系统
    │   ├── spawn_system.py     # 刷新系统
    │   ├── collision_system.py # 碰撞检测
    │   ├── score_system.py     # 分数系统
    │   ├── ranking_system.py   # 排行榜系统
    │   └── skin_system.py      # 皮肤系统
    │
    └── ui/                     # UI 组件
        ├── button.py           # 通用按钮
        ├── hud.py              # 游戏内 HUD
        └── boss_hp_bar.py      # Boss 血条组件
```

---

## 架构概览

采用 **场景模式（Scene Pattern）** 作为核心架构：

```
┌─────────────┐
│   Game 主循环 │
│  handle →   │
│  update →   │  每个场景独立管理自身的输入、更新和渲染
│  draw       │
└──────┬──────┘
       │
  ┌────┴────────────────────────┐
  │  Scene Manager              │
  │  menu → difficulty → game   │
  │    ↑         ↓              │
  │    └── pause/gameover ──────┘
  └─────────────────────────────┘
```

- **场景**：每种游戏画面是一个独立场景类，同一时刻仅一个场景激活
- **实体**：玩家、敌人、Boss、子弹均继承 `pygame.sprite.Sprite`
- **系统**：刷新、碰撞、分数、排行榜、皮肤各司其职，通过事件通信
- **资源**：`ResourceManager` 单例负责图片/音效/字体的加载与缓存
- **数据**：排行榜和皮肤配置以 JSON 格式持久化到 `data/` 目录

### 技术约束

- 纯 Pygame，无额外游戏框架
- 无数据库（仅 JSON 文件存储）
- 无网络功能
- 无多线程 / 协程
- 所有资源从 `assets/` 目录加载

---

## 配置

所有游戏常量定义在 `src/core/settings.py`：

| 配置项 | 值 |
|--------|-----|
| 窗口尺寸 | 480 × 720 |
| 帧率 | 60 FPS |
| 玩家生命值 | 100 |
| 玩家速度 | 6 |
| 玩家攻击力 | 10 |
| 基础射击间隔 | 0.25s |
| 无敌帧 | 0.5s |
| 护盾吸收量 | 100 |

---

## 许可

仅供学习与个人娱乐使用。
