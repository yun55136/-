"""敌人实体 — 单类实现三种敌人: scout / shooter / tank"""

import random
import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    ENEMY_SCOUT_HP, ENEMY_SCOUT_SPEED, ENEMY_SCOUT_SCORE,
    ENEMY_SHOOTER_HP, ENEMY_SHOOTER_SPEED, ENEMY_SHOOTER_ATTACK,
    ENEMY_SHOOTER_INTERVAL, ENEMY_SHOOTER_SCORE,
    ENEMY_TANK_HP, ENEMY_TANK_SPEED, ENEMY_TANK_SCORE,
    ENEMY_BULLET_SPEED,
)
from src.core.resource_manager import ResourceManager
from src.entities.bullet import Bullet


class Enemy(pygame.sprite.Sprite):
    """敌人 — type: scout | shooter | tank"""

    TYPES = {
        "scout": {
            "hp": ENEMY_SCOUT_HP,
            "speed": ENEMY_SCOUT_SPEED,
            "score": ENEMY_SCOUT_SCORE,
            "image_key": "enemy_scout",
        },
        "shooter": {
            "hp": ENEMY_SHOOTER_HP,
            "speed": ENEMY_SHOOTER_SPEED,
            "score": ENEMY_SHOOTER_SCORE,
            "attack": ENEMY_SHOOTER_ATTACK,
            "shoot_interval": ENEMY_SHOOTER_INTERVAL,
            "image_key": "enemy_shooter",
        },
        "tank": {
            "hp": ENEMY_TANK_HP,
            "speed": ENEMY_TANK_SPEED,
            "score": ENEMY_TANK_SCORE,
            "image_key": "enemy_tank",
        },
    }

    def __init__(self, x: float, y: float, enemy_type: str = "scout"):
        super().__init__()
        self.rm = ResourceManager()

        self.enemy_type = enemy_type
        cfg = self.TYPES[enemy_type]

        self.max_hp = cfg["hp"]
        self.hp = cfg["hp"]
        self.speed = cfg["speed"]
        self.score = cfg["score"]
        self.attack_power = cfg.get("attack", 0)
        self.shoot_interval = cfg.get("shoot_interval", 0)

        # 加载图片
        scale_map = {"scout": (64, 64), "shooter": (70, 80), "tank": (100, 110)}
        img = self.rm.get_image(cfg["image_key"])
        if img:
            size = scale_map.get(enemy_type, (40, 40))
            self.image = pygame.transform.scale(img, size)
        else:
            color_map = {"scout": (255, 100, 100), "shooter": (255, 180, 100),
                         "tank": (180, 100, 100)}
            s_w, s_h = scale_map.get(enemy_type, (40, 40))
            self.image = pygame.Surface((s_w, s_h), pygame.SRCALPHA)
            self.image.fill(color_map.get(enemy_type, (255, 0, 0)))

        self.rect = self.image.get_rect(center=(x, y))
        self.x = float(x)
        self.y = float(y)

        # 射击
        self.shoot_timer = random.uniform(0, self.shoot_interval) if self.shoot_interval else 0
        self.bullets = pygame.sprite.Group()

        # scout特有：追踪玩家
        self.target_x = x

        # shooter特有：入场移动
        if enemy_type == "shooter":
            self.entering = True
            self.target_y = random.uniform(30, SCREEN_HEIGHT * 0.125)
        else:
            self.entering = False
            self.target_y = y

    def update(self, dt: float, player_pos: tuple[float, float] | None = None):
        """更新敌人"""
        if self.enemy_type == "scout":
            self._update_scout(dt, player_pos)
        elif self.enemy_type == "tank":
            self._update_tank(dt)
        elif self.enemy_type == "shooter":
            self._update_shooter(dt, player_pos)

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

        # 超出屏幕移除
        if self.rect.top > SCREEN_HEIGHT + 50:
            self.kill()

    def _update_scout(self, dt, player_pos):
        """侦查怪：直线向前移动"""
        self.y += self.speed * dt * 60

    def _update_tank(self, dt):
        """肉盾怪：缓慢向下"""
        self.y += self.speed * dt * 60

    def _update_shooter(self, dt, player_pos):
        """攻击怪：入场移动到屏幕上方1/8随机位置，就位后开始射击"""
        if self.entering:
            self.y += self.speed * dt * 60
            if self.y >= self.target_y:
                self.y = self.target_y
                self.entering = False
        else:
            self.shoot_timer += dt
            if self.shoot_timer >= self.shoot_interval and player_pos:
                self.shoot_timer = 0.0
                bullet = Bullet(self.rect.centerx, self.rect.bottom,
                                ENEMY_BULLET_SPEED, self.attack_power,
                                owner="enemy")
                self.bullets.add(bullet)

    def take_damage(self, damage: int) -> bool:
        """受到伤害，返回是否死亡"""
        self.hp -= damage
        return self.hp <= 0
