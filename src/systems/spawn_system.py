"""刷怪系统 — 管理敌人生成和Boss出场"""

import random
import pygame
from src.core.settings import (
    SCREEN_WIDTH, SPAWN_X_MARGIN, SPAWN_Y_OFFSET,
    SPAWN_INTERVAL_BASE, SPAWN_INTERVAL_MIN, SPAWN_DIFFICULTY_MULT,
    BOSS_TRIGGERS,
    ENEMY_SCOUT_SPAWN_RATE, ENEMY_SHOOTER_SPAWN_RATE, ENEMY_TANK_SPAWN_RATE,
)
from src.entities.enemy import Enemy
from src.entities.boss import Boss


class SpawnSystem:
    """管理敌人和Boss的生成"""

    def __init__(self):
        self.spawn_timer = 0.0
        self.spawn_interval = SPAWN_INTERVAL_BASE
        self.difficulty = "easy"
        self.score = 0

        # Boss追踪
        self.boss_triggers: list[int] = []
        self.boss_triggered: set[int] = set()  # 已触发的分数节点
        self.boss_active = False
        self.boss_defeated_count = 0
        self.all_bosses_defeated = False

        # 待生成的召唤怪
        self.pending_summons: list[dict] = []

    def set_difficulty(self, difficulty: str):
        """设置难度并重置Boss触发条件"""
        self.difficulty = difficulty
        self.boss_triggers = list(BOSS_TRIGGERS.get(difficulty, [3000]))
        self.boss_triggered = set()
        self.boss_active = False
        self.boss_defeated_count = 0
        self.all_bosses_defeated = False
        self.pending_summons.clear()

    def set_score(self, score: int):
        """更新当前分数"""
        self.score = score

    def reset(self):
        """重置刷怪系统"""
        self.spawn_timer = 0.0
        self.spawn_interval = SPAWN_INTERVAL_BASE
        self.boss_triggered = set()
        self.boss_active = False
        self.boss_defeated_count = 0
        self.all_bosses_defeated = False
        self.pending_summons.clear()

    def update(self, dt: float) -> dict | None:
        """
        每帧更新，返回该帧应生成的实体信息
        返回 None 表示无生成，
        返回 {"type": "enemy", "enemy_type": str, "x": float, "y": float}
        返回 {"type": "boss", "boss_type": str}
        返回 {"type": "summon", "enemy_type": str, "x": float, "y": float}
        """
        # 检查Boss触发
        boss_result = self._check_boss_trigger()
        if boss_result:
            return boss_result

        # Boss存活时不刷普通怪
        if self.boss_active:
            return None

        # 处理召唤队列
        if self.pending_summons:
            return self.pending_summons.pop(0)

        # 普通刷怪
        self.spawn_timer += dt
        diff_mult = SPAWN_DIFFICULTY_MULT.get(self.difficulty, 1.0)
        self.spawn_interval = max(
            SPAWN_INTERVAL_MIN,
            (SPAWN_INTERVAL_BASE - (self.score / 5000) * 0.3) * diff_mult
        )

        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0.0
            return self._spawn_enemy()

        return None

    def _check_boss_trigger(self) -> dict | None:
        """检查是否触发Boss"""
        if self.all_bosses_defeated or self.boss_active:
            return None

        for trigger_score in self.boss_triggers:
            if trigger_score in self.boss_triggered:
                continue
            if self.score >= trigger_score:
                self.boss_triggered.add(trigger_score)
                self.boss_active = True

                # 按出场顺序决定Boss类型：第1个小型，第2个中型，第3个大型
                boss_index = len(self.boss_triggered) - 1
                boss_types = ["small", "medium", "large"]
                boss_type = boss_types[min(boss_index, 2)]

                return {"type": "boss", "boss_type": boss_type, "trigger_score": trigger_score}

        return None

    def _spawn_enemy(self) -> dict | None:
        """生成普通敌人"""
        # 根据分数段调整概率
        if self.score < 3000:
            # 前期：侦查怪为主
            rates = {"scout": 0.60, "shooter": 0.25, "tank": 0.15}
        elif self.score < 10000:
            # 中期：攻击怪增加
            rates = {"scout": 0.35, "shooter": 0.40, "tank": 0.25}
        else:
            # 后期：肉盾怪大量出现
            rates = {"scout": 0.20, "shooter": 0.30, "tank": 0.50}

        r = random.random()
        cumulative = 0.0
        enemy_type = "scout"
        for etype, prob in rates.items():
            cumulative += prob
            if r < cumulative:
                enemy_type = etype
                break

        x = random.randint(SPAWN_X_MARGIN, SCREEN_WIDTH - SPAWN_X_MARGIN)
        y = SPAWN_Y_OFFSET

        return {"type": "enemy", "enemy_type": enemy_type, "x": x, "y": y}

    def on_boss_defeated(self):
        """Boss被击败时调用"""
        self.boss_active = False
        self.boss_defeated_count += 1

        if self.boss_defeated_count >= len(self.boss_triggers):
            self.all_bosses_defeated = True

    def add_summons(self, enemy_type: str, count: int, boss_rect):
        """添加Boss召唤的小怪（在Boss周围随机位置）"""
        for _ in range(count):
            x = boss_rect.centerx + random.randint(-60, 60)
            y = boss_rect.bottom + random.randint(0, 40)
            self.pending_summons.append({
                "type": "summon",
                "enemy_type": enemy_type,
                "x": x,
                "y": y,
            })
