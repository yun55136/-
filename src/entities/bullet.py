"""子弹实体"""

import pygame
from src.core.resource_manager import ResourceManager


class Bullet(pygame.sprite.Sprite):
    """子弹 — 通过 owner 区分玩家/敌方"""

    def __init__(self, x: float, y: float, speed: float, damage: int,
                 owner: str = "player", homing: bool = False,
                 target: pygame.sprite.Sprite | None = None,
                 vx: float = 0.0, vy: float | None = None,
                 lifetime: float = 0.0, explode_radius: float = 0.0):
        super().__init__()
        self.rm = ResourceManager()

        self.owner = owner
        self.speed = speed
        self.damage = damage
        self.homing = homing
        self.target = target
        self.vx = vx
        self.vy = vy if vy is not None else speed
        self.lifetime = lifetime
        self.explode_radius = explode_radius
        self.exploded = False

        # 加载图片并缩放，追踪导弹更大
        if owner == "player":
            img = self.rm.get_image("bullet_player")
            if img:
                self.image = pygame.transform.scale(img, (20, 20))
            else:
                self.image = self._make_fallback((0, 255, 255), (12, 24))
        elif homing:
            img = self.rm.get_image("bullet_enemy")
            if img:
                self.image = pygame.transform.scale(img, (28, 28))
            else:
                self.image = self._make_fallback((255, 80, 0), (20, 20))
        else:
            img = self.rm.get_image("bullet_enemy")
            if img:
                self.image = pygame.transform.scale(img, (20, 20))
            else:
                self.image = self._make_fallback((255, 100, 0), (12, 24))

        self.rect = self.image.get_rect(center=(x, y))
        self.x = float(x)
        self.y = float(y)

    def _make_fallback(self, color: tuple, size: tuple[int, int]) -> pygame.Surface:
        surf = pygame.Surface(size, pygame.SRCALPHA)
        surf.fill(color)
        return surf

    def update(self, dt: float):
        """更新子弹位置"""
        # 寿命倒计时
        if self.lifetime > 0:
            self.lifetime -= dt
            if self.lifetime <= 0:
                self.exploded = True
                self.lifetime = 0
                return

        if self.homing and self.target and getattr(self.target, 'is_alive', True):
            dx = self.target.rect.centerx - self.x
            dy = self.target.rect.centery - self.y
            dist = max((dx ** 2 + dy ** 2) ** 0.5, 1)
            homing_speed = abs(self.speed)
            self.x += (dx / dist) * homing_speed * 0.3 * dt * 60
            self.y += homing_speed * dt * 60
        else:
            self.x += self.vx * dt * 60
            self.y += self.vy * dt * 60

        self.rect.centerx = int(self.x)
        self.rect.centery = int(self.y)

        # 超出屏幕则移除
        if (self.rect.bottom < -20 or self.rect.top > 740 or
                self.rect.right < -20 or self.rect.left > 500):
            self.kill()
