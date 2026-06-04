"""Boss血条UI组件（独立版本，供场景直接使用）"""

import pygame
from src.core.settings import SCREEN_WIDTH, GREEN, YELLOW, RED, WHITE
from src.core.resource_manager import ResourceManager


class BossHPBar:
    """Boss血条 — 独立的可复用组件"""

    def __init__(self):
        self.rm = ResourceManager()
        self.visible = False
        self.boss_name = ""
        self.hp = 0
        self.max_hp = 0

    def set_boss(self, boss):
        """设置要显示的Boss"""
        if boss:
            self.visible = True
            self.boss_name = boss.name
            self.hp = boss.hp
            self.max_hp = boss.max_hp
        else:
            self.visible = False
            self.hp = 0
            self.max_hp = 0

    def update(self, boss):
        """更新Boss血量数据"""
        if boss and boss.alive():
            self.visible = True
            self.hp = boss.hp
            self.max_hp = boss.max_hp
        else:
            self.visible = False

    def draw(self, screen: pygame.Surface):
        """绘制Boss血条"""
        if not self.visible or self.max_hp <= 0:
            return

        bar_width = int(SCREEN_WIDTH * 0.8)
        bar_height = 20
        x = (SCREEN_WIDTH - bar_width) // 2
        y = 5

        # 名称
        name_surf = self.rm.make_text(f"【{self.boss_name}】", 16, WHITE)
        screen.blit(name_surf, (x, y - 18))

        # 背景
        pygame.draw.rect(screen, (40, 40, 40),
                         (x, y, bar_width, bar_height), border_radius=3)

        # 血量
        ratio = self.hp / self.max_hp
        if ratio > 0.6:
            color = GREEN
        elif ratio > 0.3:
            color = YELLOW
        else:
            color = RED

        fill_width = int(bar_width * ratio)
        pygame.draw.rect(screen, color,
                         (x, y, fill_width, bar_height), border_radius=3)

        # 数值
        hp_text = self.rm.make_text(
            f"{self.hp} / {self.max_hp}", 16, WHITE
        )
        screen.blit(hp_text, (x + bar_width // 2 - hp_text.get_width() // 2, y + 2))
