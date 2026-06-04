"""Boss实体 — 单类实现小型/中型/大型Boss"""

import random
import math
import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    BOSS_SMALL_HP, BOSS_SMALL_SPEED, BOSS_SMALL_SCORE, BOSS_SMALL_SKILL_INTERVAL,
    BOSS_MEDIUM_HP, BOSS_MEDIUM_SPEED, BOSS_MEDIUM_SCORE, BOSS_MEDIUM_SKILL_INTERVAL,
    BOSS_LARGE_HP, BOSS_LARGE_SPEED, BOSS_LARGE_SCORE, BOSS_LARGE_SKILL_INTERVAL,
    BOSS_RAGE_THRESHOLD, BOSS_RAGE_SPEED_MULT, BOSS_RAGE_SKILL_MULT,
    ENEMY_BULLET_SPEED,
)
from src.core.resource_manager import ResourceManager
from src.entities.bullet import Bullet


class Boss(pygame.sprite.Sprite):
    """Boss — boss_type: small | medium | large"""

    CONFIG = {
        "small": {
            "hp": BOSS_SMALL_HP,
            "speed": BOSS_SMALL_SPEED,
            "score": BOSS_SMALL_SCORE,
            "skill_interval": BOSS_SMALL_SKILL_INTERVAL,
            "image_key": "boss_small",
            "name": "Small Boss",
            "scale": (130, 130),
        },
        "medium": {
            "hp": BOSS_MEDIUM_HP,
            "speed": BOSS_MEDIUM_SPEED,
            "score": BOSS_MEDIUM_SCORE,
            "skill_interval": BOSS_MEDIUM_SKILL_INTERVAL,
            "image_key": "boss_medium",
            "name": "Medium Boss",
            "scale": (160, 148),
        },
        "large": {
            "hp": BOSS_LARGE_HP,
            "speed": BOSS_LARGE_SPEED,
            "score": BOSS_LARGE_SCORE,
            "skill_interval": BOSS_LARGE_SKILL_INTERVAL,
            "image_key": "boss_large",
            "name": "Large Boss",
            "scale": (260, 230),
        },
    }

    def __init__(self, boss_type: str = "small"):
        super().__init__()
        self.rm = ResourceManager()

        self.boss_type = boss_type
        cfg = self.CONFIG[boss_type]

        self.max_hp = cfg["hp"]
        self.hp = cfg["hp"]
        self.base_speed = cfg["speed"]
        self.speed = cfg["speed"]
        self.score = cfg["score"]
        self.base_skill_interval = cfg["skill_interval"]
        self.skill_interval = cfg["skill_interval"]
        self.name = cfg["name"]

        # 加载图片
        img = self.rm.get_image(cfg["image_key"])
        if img:
            self.image = pygame.transform.scale(img, cfg["scale"])
        else:
            s = cfg["scale"][0]
            self.image = pygame.Surface((s, s), pygame.SRCALPHA)
            self.image.fill((255, 0, 0))

        self.rect = self.image.get_rect(
            center=(SCREEN_WIDTH // 2, -60)
        )
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        # 技能系统
        self.skill_timer = 0.0
        self.skill_decision_timer = 0.0
        self.state = "entering"  # entering | idle | skill | decision
        self.current_skill: str | None = None
        self.skill_phase_timer = 0.0
        self.last_skills: list[str] = []  # 最近使用的技能
        self.skill_consecutive_count: int = 0  # 连续使用同一技能的次数

        # 激光预警
        self.laser_warning_active = False
        self.laser_warning_timer = 0.0
        self.laser_active = False
        self.laser_timer = 0.0
        self.laser_positions: list[tuple] = []  # 存储激光位置

        # 子弹
        self.bullets = pygame.sprite.Group()

        # 狂暴
        self.is_rage = False
        self.rage_announced = False

        # 进入动画
        self.entry_target_y = 80.0

    @property
    def hp_ratio(self) -> float:
        return self.hp / self.max_hp if self.max_hp > 0 else 0

    # ====== 技能定义 ======

    def _get_skills(self) -> list[str]:
        """获取当前Boss类型的技能列表"""
        if self.boss_type == "small":
            return ["triple_shot", "charge", "summon_scouts"]
        elif self.boss_type == "medium":
            return ["fan_shot", "cross_laser", "summon_shooters"]
        elif self.boss_type == "large":
            return ["wide_fan", "homing_missile", "summon_tanks"]
        return []

    # ====== 更新 ======

    def update(self, dt: float, player_pos: tuple[float, float] | None = None,
               bullets_group: pygame.sprite.Group | None = None):
        """更新Boss"""
        self._player_pos = player_pos  # 存下来供技能方法使用
        self._check_rage()

        if self.state == "entering":
            self._update_entering(dt)
        elif self.state == "idle":
            self._update_idle(dt)
        elif self.state == "skill":
            self._update_skill(dt, player_pos, bullets_group)
            # 安全阀：技能超过10秒强制结束
            if self.skill_phase_timer > 10.0:
                self._end_skill()
        elif self.state == "decision":
            self._update_decision(dt, player_pos)

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def _update_entering(self, dt):
        """入场动画"""
        self.y += 2.0 * dt * 60
        if self.y >= self.entry_target_y:
            self.y = self.entry_target_y
            self.state = "idle"
            self.skill_decision_timer = 1.0  # 短暂延迟后释放技能

    def _update_idle(self, dt):
        """空闲移动"""
        # 左右缓慢移动
        self.x += math.sin(pygame.time.get_ticks() * 0.001) * 1.5 * dt * 60
        self.x = max(20, min(SCREEN_WIDTH - self.rect.width - 20, self.x))

        self.skill_decision_timer -= dt
        if self.skill_decision_timer <= 0:
            self._choose_skill()

    def _update_decision(self, dt, player_pos):
        """决策阶段"""
        self.skill_decision_timer -= dt
        self.x += math.sin(pygame.time.get_ticks() * 0.001) * 1.5 * dt * 60
        self.x = max(20, min(SCREEN_WIDTH - self.rect.width - 20, self.x))
        if self.skill_decision_timer <= 0:
            self._choose_skill()

    def _update_skill(self, dt, player_pos, bullets_group):
        """执行当前技能"""
        if self.current_skill == "triple_shot":
            self._do_triple_shot(dt, bullets_group)
        elif self.current_skill == "charge":
            self._do_charge(dt)
        elif self.current_skill in ("summon_scouts", "summon_shooters", "summon_tanks"):
            self._do_summon(dt)
        elif self.current_skill == "fan_shot":
            self._do_fan_shot(dt, bullets_group)
        elif self.current_skill == "cross_laser":
            self._do_cross_laser(dt)
        elif self.current_skill == "wide_fan":
            self._do_wide_fan(dt, bullets_group)
        elif self.current_skill == "homing_missile":
            self._do_homing_missile(dt, player_pos, bullets_group)

    # ====== 技能选择 ======

    def _choose_skill(self):
        """选择技能：同一技能最多连续2次，之后必须换"""
        skills = self._get_skills()
        last = self.last_skills[-1] if self.last_skills else None

        if self.skill_consecutive_count >= 2 and len(skills) > 1:
            # 已连续2次，排除该技能
            available = [s for s in skills if s != last]
        else:
            available = list(skills)

        chosen = random.choice(available)

        # 跟踪连续计数
        if chosen == last:
            self.skill_consecutive_count += 1
        else:
            self.skill_consecutive_count = 1
        self.last_skills.append(chosen)
        if len(self.last_skills) > 5:
            self.last_skills.pop(0)

        self.current_skill = chosen
        self.skill_phase_timer = 0.0
        self.state = "skill"

    def _end_skill(self):
        """结束当前技能，进入决策"""
        self.current_skill = None
        self.state = "decision"
        self.skill_decision_timer = self.skill_interval

    # ====== 技能实现 ======

    # --- 小型Boss技能 ---

    def _do_triple_shot(self, dt, bullets_group):
        """发射单颗子弹，同时左右移动"""
        self.skill_phase_timer += dt
        # 移动中射击
        self.x += math.sin(pygame.time.get_ticks() * 0.002) * 2.0 * dt * 60
        self.x = max(20, min(SCREEN_WIDTH - self.rect.width - 20, self.x))

        if self.skill_phase_timer >= 0.1 and not getattr(self, '_shot_done', False):
            self._shot_done = True
            bullet = Bullet(self.rect.centerx, self.rect.bottom,
                            ENEMY_BULLET_SPEED, 15, owner="enemy")
            bullets_group.add(bullet)
            self.rm.play_sound("shoot", 0.4)
        if self.skill_phase_timer >= 1.0:
            self._shot_done = False
            self._end_skill()

    def _do_charge(self, dt):
        """冲锋：仅在前方有玩家时发动"""
        # 没有玩家位置信息则跳过
        player_pos = getattr(self, '_player_pos', None)
        if not player_pos:
            self._end_skill()
            return

        px, py = player_pos
        self.skill_phase_timer += dt
        if self.skill_phase_timer <= 1.5:
            # 蓄力阶段：轻微抖动
            self.x += random.uniform(-1, 1) * dt * 60
        elif self.skill_phase_timer <= 2.5:
            # 冲锋阶段：向玩家方向快速移动
            # 水平方向也朝玩家偏移
            if px > self.x:
                self.x += min(3.0 * dt * 60, px - self.x)
            elif px < self.x:
                self.x -= min(3.0 * dt * 60, self.x - px)
            target_y = SCREEN_HEIGHT - 100
            self.y += 8.0 * dt * 60
            if self.y > target_y:
                self.y = target_y
        else:
            # 返回
            self.y -= 3.0 * dt * 60
            if self.y <= self.entry_target_y:
                self.y = self.entry_target_y
                self._end_skill()

    def _do_summon(self, dt):
        """召唤小弟（由SpawnSystem处理）"""
        self.skill_phase_timer += dt
        if self.skill_phase_timer >= 1.0:
            self._end_skill()

    # --- 中型Boss技能 ---

    def _do_fan_shot(self, dt, bullets_group):
        """扇形弹幕：5发，沿计算方向飞行"""
        self.skill_phase_timer += dt
        if self.skill_phase_timer >= 0.1 and not getattr(self, '_fan_done', False):
            self._fan_done = True
            spread = 90  # 总散射角度
            for i in range(5):
                angle = math.radians(-spread / 2 + i * spread / 4)
                vx = math.sin(angle) * ENEMY_BULLET_SPEED
                vy = math.cos(angle) * ENEMY_BULLET_SPEED
                bullet = Bullet(self.rect.centerx, self.rect.bottom,
                                ENEMY_BULLET_SPEED, 15, owner="enemy",
                                vx=vx, vy=vy)
                bullets_group.add(bullet)
            self.rm.play_sound("shoot", 0.7)
        if self.skill_phase_timer >= 1.0:
            self._fan_done = False
            self._end_skill()

    def _do_cross_laser(self, dt):
        """十字激光：预警2秒 → 激光3秒（Boss可移动）"""
        self.skill_phase_timer += dt
        if self.skill_phase_timer <= 2.0:
            self.laser_warning_active = True
            self.laser_active = False
        elif self.skill_phase_timer <= 5.0:
            self.laser_warning_active = False
            self.laser_active = True
            # Boss 激光期间左右移动
            self.x += math.sin(pygame.time.get_ticks() * 0.001) * 1.5 * dt * 60
            self.x = max(20, min(SCREEN_WIDTH - self.rect.width - 20, self.x))
        else:
            self.laser_warning_active = False
            self.laser_active = False
            self._end_skill()

    # --- 大型Boss技能 ---

    def _do_wide_fan(self, dt, bullets_group):
        """扇形散射：10颗，沿计算方向飞行"""
        self.skill_phase_timer += dt
        if self.skill_phase_timer >= 0.1 and not getattr(self, '_wide_fan_done', False):
            self._wide_fan_done = True
            spread = 100
            count = 10
            for i in range(count):
                angle = math.radians(-spread / 2 + i * spread / (count - 1))
                vx = math.sin(angle) * ENEMY_BULLET_SPEED
                vy = math.cos(angle) * ENEMY_BULLET_SPEED
                bullet = Bullet(self.rect.centerx, self.rect.bottom,
                                ENEMY_BULLET_SPEED, 20, owner="enemy",
                                vx=vx, vy=vy)
                bullets_group.add(bullet)
            self.rm.play_sound("shoot", 0.8)
        if self.skill_phase_timer >= 1.0:
            self._wide_fan_done = False
            self._end_skill()

    def _do_homing_missile(self, dt, player_pos, bullets_group):
        """追踪导弹：1颗，2秒后爆炸范围伤害"""
        self.skill_phase_timer += dt
        if self.skill_phase_timer >= 0.2 and not getattr(self, '_missile_done', False):
            self._missile_done = True
            bullet = Bullet(self.rect.centerx, self.rect.bottom,
                            3, 25, owner="enemy", homing=True,
                            lifetime=2.0, explode_radius=80)
            bullets_group.add(bullet)
            self.rm.play_sound("shoot", 0.7)
        if self.skill_phase_timer >= 2.0:
            self._missile_done = False
            self._end_skill()

    # ====== 狂暴 ======

    def _check_rage(self):
        if not self.is_rage and self.hp_ratio < BOSS_RAGE_THRESHOLD:
            self.is_rage = True
            self.skill_interval = self.base_skill_interval * BOSS_RAGE_SKILL_MULT
            if self.boss_type != "large":
                self.speed = self.base_speed * BOSS_RAGE_SPEED_MULT

    # ====== 伤害 ======

    def take_damage(self, damage: int) -> bool:
        """受到伤害，返回是否死亡"""
        self.hp -= damage
        return self.hp <= 0

    # ====== 激光碰撞检测 ======

    def get_laser_rects(self) -> list[pygame.Rect]:
        """获取当前活跃激光的碰撞矩形"""
        rects = []
        if self.laser_active:
            # 水平激光
            rects.append(pygame.Rect(0, self.rect.centery - 5,
                                     SCREEN_WIDTH, 10))
            # 垂直激光
            rects.append(pygame.Rect(self.rect.centerx - 5, 0,
                                     10, SCREEN_HEIGHT))
        return rects
