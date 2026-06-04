"""游戏全局设置"""

import pygame

# ====== 窗口 ======
SCREEN_WIDTH = 480
SCREEN_HEIGHT = 720
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)
FPS = 60
GAME_TITLE = "Air Combat"

# ====== 颜色 ======
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 60, 60)
GREEN = (60, 255, 60)
YELLOW = (255, 255, 60)
BLUE = (60, 160, 255)
PURPLE = (180, 60, 255)
ORANGE = (255, 180, 60)
GRAY = (128, 128, 128)
DARK_GRAY = (40, 40, 40)
OVERLAY = (0, 0, 0, 153)  # 60% 透明度遮罩

# ====== 玩家初始属性 ======
PLAYER_MAX_HP = 100
PLAYER_SPEED = 6
PLAYER_SHOOT_INTERVAL = 0.25  # 秒
PLAYER_ATTACK = 10
PLAYER_START_LEVEL = 1

# ====== 技能 ======
FIRE_BUFF_DURATION = 6.0    # 火力强化持续6秒
FIRE_BUFF_COOLDOWN = 20.0   # 冷却20秒
SHIELD_DURATION = 10.0      # 护盾持续10秒
SHIELD_COOLDOWN = 20.0      # 冷却20秒
SHIELD_ABSORB = 100         # 护盾吸收100伤害
FIRE_BUFF_MULTIPLIER = 2.0  # 攻击速度翻倍

# ====== 敌人属性 ======
ENEMY_SCOUT_HP = 22
ENEMY_SCOUT_SPEED = 4
ENEMY_SCOUT_SCORE = 50
ENEMY_SCOUT_SPAWN_RATE = 0.50

ENEMY_SHOOTER_HP = 20
ENEMY_SHOOTER_SPEED = 3  # 入场移动速度
ENEMY_SHOOTER_ATTACK = 10
ENEMY_SHOOTER_INTERVAL = 2.0
ENEMY_SHOOTER_SCORE = 80
ENEMY_SHOOTER_SPAWN_RATE = 0.30

ENEMY_TANK_HP = 80
ENEMY_TANK_SPEED = 1.5
ENEMY_TANK_SCORE = 200
ENEMY_TANK_SPAWN_RATE = 0.20

# ====== Boss属性 ======
# 小型Boss
BOSS_SMALL_HP = 1000
BOSS_SMALL_SPEED = 4
BOSS_SMALL_SCORE = 1000
BOSS_SMALL_SKILL_INTERVAL = 1.0

# 中型Boss
BOSS_MEDIUM_HP = 2500
BOSS_MEDIUM_SPEED = 3
BOSS_MEDIUM_SCORE = 3000
BOSS_MEDIUM_SKILL_INTERVAL = 1.5

# 大型Boss
BOSS_LARGE_HP = 5000
BOSS_LARGE_SPEED = 0
BOSS_LARGE_SCORE = 8000
BOSS_LARGE_SKILL_INTERVAL = 2.0

# Boss狂暴阈值
BOSS_RAGE_THRESHOLD = 0.30
BOSS_RAGE_SPEED_MULT = 1.20
BOSS_RAGE_SKILL_MULT = 0.70  # 间隔乘以0.7 = 频率提升30%

# ====== 难度 ======
DIFFICULTY_EASY = "easy"
DIFFICULTY_NORMAL = "normal"
DIFFICULTY_HARD = "hard"

# 各难度Boss触发分数
BOSS_TRIGGERS = {
    "easy": [1000],
    "normal": [1000, 4000],
    "hard": [1000, 4500, 10000],
}

# ====== 刷怪 ======
SPAWN_INTERVAL_BASE = 1.2       # 基础刷怪间隔(秒)
SPAWN_INTERVAL_MIN = 0.4        # 最小刷怪间隔
SPAWN_DIFFICULTY_MULT = {       # 难度刷怪间隔倍率 (<1 更快, >1 更慢)
    "easy": 1.3,
    "normal": 1.0,
    "hard": 0.75,
}
SPAWN_X_MARGIN = 40             # 左右边距
SPAWN_Y_OFFSET = -40            # 出生点Y偏移

# ====== 子弹 ======
PLAYER_BULLET_SPEED = -10
ENEMY_BULLET_SPEED = 5

# ====== 排行榜 ======
RANKING_MAX_ENTRIES = 5
RANKING_FILE = "data/ranking.json"
PLAYER_CONFIG_FILE = "data/player_config.json"

# ====== 资源路径 ======
ASSETS_IMAGES = "assets/images"
ASSETS_SOUNDS = "assets/sounds"
ASSETS_FONTS = "assets/fonts"

# ====== 皮肤 ======
SKINS = ["blue", "red", "purple"]
SKIN_NAMES = {"blue": "Blue Fighter", "red": "Red Fighter", "purple": "Purple Fighter"}

# ====== 字体 ======
FONT_NAME = None  # 使用英文像素字体 (PixelPowerline)
FONT_SIZE_SMALL = 16
FONT_SIZE_NORMAL = 22
FONT_SIZE_LARGE = 32
FONT_SIZE_HUGE = 48
