"""玩家实体"""

import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    PLAYER_MAX_HP, PLAYER_SPEED, PLAYER_SHOOT_INTERVAL, PLAYER_ATTACK,
    FIRE_BUFF_DURATION, FIRE_BUFF_COOLDOWN, FIRE_BUFF_MULTIPLIER,
    SHIELD_DURATION, SHIELD_COOLDOWN, SHIELD_ABSORB,
    PLAYER_BULLET_SPEED,
)
from src.core.resource_manager import ResourceManager
from src.entities.bullet import Bullet


class Player(pygame.sprite.Sprite):
    """玩家战机"""

    def __init__(self, skin: str = "blue"):
        super().__init__()
        self.rm = ResourceManager()

        # 皮肤
        self.skin = skin
        self._load_skin()

        self.rect = self.image.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 120)
        )
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        # 属性
        self.max_hp = PLAYER_MAX_HP
        self.hp = PLAYER_MAX_HP
        self.is_alive = True
        self.speed = PLAYER_SPEED

        self.attack = PLAYER_ATTACK
        self.level = 1
        self.boss_kills = 0  # 击败Boss计数

        # 射击
        self.shoot_timer = 0.0
        self.shoot_interval = PLAYER_SHOOT_INTERVAL
        self.bullets = pygame.sprite.Group()

        # 技能1：火力强化
        self.fire_buff_active = False
        self.fire_buff_timer = 0.0
        self.fire_buff_cooldown_timer = 0.0
        self.fire_buff_cooldown = FIRE_BUFF_COOLDOWN

        # 技能2：能量护盾
        self.shield_active = False
        self.shield_timer = 0.0
        self.shield_cooldown_timer = 0.0
        self.shield_cooldown = SHIELD_COOLDOWN
        self.shield_hp = 0

        # 无敌帧（受伤后短暂无敌）
        self.invincible_timer = 0.0

    def _load_skin(self):
        """加载皮肤图片"""
        skin_map = {"blue": "player_blue", "red": "player_red", "purple": "player_purple"}
        key = skin_map.get(self.skin, "player_blue")
        img = self.rm.get_image(key)
        if not img:
            img = self.rm.get_image("player_default")
        if img:
            self.image = img
            # 缩放：保留透明通道，等比缩放到 64x60
            self.image = pygame.transform.scale(img, (96, 84))
        else:
            self.image = self._make_fallback((0, 120, 255))

    def _make_fallback(self, color: tuple) -> pygame.Surface:
        surf = pygame.Surface((96, 84), pygame.SRCALPHA)
        surf.fill(color)
        return surf

    # ====== 输入处理 ======

    def handle_input(self, pressed: set, dt: float):
        """处理移动输入 — 纯事件驱动，不依赖 get_pressed()"""
        dx, dy = 0.0, 0.0

        if pygame.K_a in pressed or pygame.K_LEFT in pressed:
            dx -= 1.0
        if pygame.K_d in pressed or pygame.K_RIGHT in pressed:
            dx += 1.0
        if pygame.K_w in pressed or pygame.K_UP in pressed:
            dy -= 1.0
        if pygame.K_s in pressed or pygame.K_DOWN in pressed:
            dy += 1.0

        # 钳制方向
        dx = max(-1.0, min(1.0, dx))
        dy = max(-1.0, min(1.0, dy))

        # 归一化对角线移动
        if dx != 0.0 and dy != 0.0:
            dx *= 0.707
            dy *= 0.707

        self.x += dx * self.speed * dt * 60
        self.y += dy * self.speed * dt * 60

        # 边界限制
        self.x = max(0.0, min(float(SCREEN_WIDTH - self.rect.width), self.x))
        self.y = max(0.0, min(float(SCREEN_HEIGHT - self.rect.height), self.y))
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def try_skill(self, key):
        """尝试释放技能"""
        if key == pygame.K_j:
            return self._activate_fire_buff()
        elif key == pygame.K_k:
            return self._activate_shield()
        return False

    def _activate_fire_buff(self) -> bool:
        if self.fire_buff_active or self.fire_buff_cooldown_timer > 0:
            return False
        self.fire_buff_active = True
        self.fire_buff_timer = FIRE_BUFF_DURATION
        self.fire_buff_cooldown_timer = FIRE_BUFF_COOLDOWN
        self.shoot_interval = PLAYER_SHOOT_INTERVAL / FIRE_BUFF_MULTIPLIER
        return True

    def _activate_shield(self) -> bool:
        if self.shield_active or self.shield_cooldown_timer > 0:
            return False
        self.shield_active = True
        self.shield_timer = SHIELD_DURATION
        self.shield_cooldown_timer = SHIELD_COOLDOWN
        self.shield_hp = SHIELD_ABSORB
        return True

    # ====== 更新 ======

    def update(self, dt: float):
        """每帧更新（仅计时器，移动由场景调用 handle_input 处理）"""
        self.update_timers(dt)

    def update_timers(self, dt: float):
        """更新射击和技能冷却（移动已在场景层处理）"""
        # 射击计时器
        self.shoot_timer += dt
        effective_interval = self.shoot_interval
        if self.fire_buff_active:
            effective_interval = PLAYER_SHOOT_INTERVAL / FIRE_BUFF_MULTIPLIER
        if self.shoot_timer >= effective_interval:
            self.shoot_timer = 0.0
            self._shoot()

        # 火力强化计时器
        if self.fire_buff_active:
            self.fire_buff_timer -= dt
            if self.fire_buff_timer <= 0:
                self.fire_buff_active = False
                self.shoot_interval = PLAYER_SHOOT_INTERVAL
        if self.fire_buff_cooldown_timer > 0 and not self.fire_buff_active:
            self.fire_buff_cooldown_timer -= dt

        # 护盾计时器
        if self.shield_active:
            self.shield_timer -= dt
            if self.shield_timer <= 0:
                self.shield_active = False
                self.shield_hp = 0
        if self.shield_cooldown_timer > 0 and not self.shield_active:
            self.shield_cooldown_timer -= dt

        # 无敌计时器
        if self.invincible_timer > 0:
            self.invincible_timer -= dt

    def _shoot(self):
        """自动射击 — Lv1:1颗, Lv2:2颗, Lv3:3颗"""
        positions = self._get_bullet_positions()
        for px, py in positions:
            bullet = Bullet(px, py, PLAYER_BULLET_SPEED,
                            self.attack, owner="player")
            self.bullets.add(bullet)

    # 根据等级重新计算子弹数
    def _get_bullet_positions(self):
        """获取子弹发射位置列表"""
        cx = self.rect.centerx
        top = self.rect.top
        if self.level == 1:
            return [(cx, top)]
        elif self.level == 2:
            return [(cx - 8, top + 5), (cx + 8, top + 5)]
        elif self.level == 3:
            return [(cx - 16, top + 8), (cx, top - 2), (cx + 16, top + 8)]
        return [(cx, top)]

    # ====== 伤害与治疗 ======

    def take_damage(self, damage: int) -> bool:
        """
        受到伤害，返回是否死亡
        """
        if self.invincible_timer > 0:
            return False

        # 护盾吸收
        if self.shield_active and self.shield_hp > 0:
            absorbed = min(damage, self.shield_hp)
            self.shield_hp -= absorbed
            damage -= absorbed
            if self.shield_hp <= 0:
                self.shield_active = False
            if damage <= 0:
                return False

        self.hp -= damage
        self.invincible_timer = 0.5  # 受伤后0.5秒无敌

        if self.hp <= 0:
            self.hp = 0
            self.is_alive = False
            return True
        return False

    def heal(self, amount: int):
        """恢复生命"""
        self.hp = min(self.hp + amount, self.max_hp)

    # ====== 升级 ======

    def on_boss_kill(self):
        """击败Boss后调用"""
        self.boss_kills += 1
        self.heal(self.max_hp // 2)  # 恢复50%

        # 升级检查
        if self.boss_kills >= 2 and self.level < 3:
            self.level = 3
            self.attack = 15
        elif self.boss_kills >= 1 and self.level < 2:
            self.level = 2
            self.attack = 12

    def reset(self):
        """重置玩家状态"""
        self.hp = self.max_hp
        self.is_alive = True
        self.level = 1
        self.attack = PLAYER_ATTACK
        self.boss_kills = 0
        self.shoot_timer = 0.0
        self.shoot_interval = PLAYER_SHOOT_INTERVAL
        self.fire_buff_active = False
        self.fire_buff_timer = 0.0
        self.fire_buff_cooldown_timer = 0.0
        self.shield_active = False
        self.shield_timer = 0.0
        self.shield_cooldown_timer = 0.0
        self.shield_hp = 0
        self.invincible_timer = 0.0
        self.bullets.empty()
        self.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 120)
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

    # ====== 绘制 ======

    def draw(self, screen: pygame.Surface):
        """绘制玩家和护盾效果"""
        # 无敌闪烁
        if self.invincible_timer > 0 and int(self.invincible_timer * 10) % 2 == 0:
            return

        screen.blit(self.image, self.rect)

        # 护盾视觉效果
        if self.shield_active:
            shield_radius = max(self.rect.width, self.rect.height) // 2 + 10
            shield_surf = pygame.Surface((shield_radius * 2, shield_radius * 2),
                                          pygame.SRCALPHA)
            pygame.draw.circle(shield_surf, (0, 150, 255, 80),
                               (shield_radius, shield_radius), shield_radius, 3)
            screen.blit(shield_surf,
                        (self.rect.centerx - shield_radius,
                         self.rect.centery - shield_radius))
