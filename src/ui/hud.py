"""HUD — 游戏内信息显示"""

import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    GREEN, YELLOW, RED, WHITE, BLUE, ORANGE,
    FONT_SIZE_SMALL, FONT_SIZE_NORMAL,
    PLAYER_MAX_HP,
)
from src.core.resource_manager import ResourceManager


class HUD:
    """游戏内抬头显示"""

    def __init__(self):
        self.rm = ResourceManager()

        # 通知消息
        self.notifications: list[dict] = []  # {"text": str, "timer": float, "color": tuple}

    def add_notification(self, text: str, duration: float = 2.0,
                         color: tuple = WHITE):
        """添加通知消息"""
        self.notifications.append({
            "text": text,
            "timer": duration,
            "duration": duration,
            "color": color,
        })

    def update(self, dt: float):
        """更新通知计时器"""
        for n in self.notifications[:]:
            n["timer"] -= dt
            if n["timer"] <= 0:
                self.notifications.remove(n)

    def draw(self, screen: pygame.Surface, player, score: int,
             difficulty: str, boss=None):
        """绘制HUD"""
        # 左上角：生命条
        self._draw_hp_bar(screen, player)
        # 左上角：分数/等级/难度
        self._draw_info(screen, player, score, difficulty)
        # 右下角：技能状态
        self._draw_skills(screen, player)
        # 护盾状态
        if player.shield_active:
            self._draw_shield_status(screen, player)
        # Boss血条
        if boss and boss.hp > 0:
            self._draw_boss_hp_bar(screen, boss)
        # 通知
        self._draw_notifications(screen)

    def _draw_hp_bar(self, screen, player):
        """绘制玩家生命条"""
        bar_width = 200
        bar_height = 16
        x, y = 10, 10

        # 背景
        pygame.draw.rect(screen, (40, 40, 40),
                         (x, y, bar_width, bar_height), border_radius=3)

        # 血量
        ratio = player.hp / player.max_hp
        color = RED

        fill_width = int(bar_width * ratio)
        pygame.draw.rect(screen, color,
                         (x, y, fill_width, bar_height), border_radius=3)

        # 文字
        label = self.rm.make_text("HP", FONT_SIZE_SMALL, WHITE)
        screen.blit(label, (x, y + bar_height + 2))

        hp_text = self.rm.make_text(
            f"{player.hp} / {player.max_hp}", FONT_SIZE_SMALL, WHITE
        )
        screen.blit(hp_text, (x + bar_width - hp_text.get_width(),
                               y + bar_height + 2))

    def _draw_info(self, screen, player, score, difficulty):
        """绘制分数/等级/难度信息"""
        y = 48
        lines = [
            f"Score: {score}",
            f"Level: Lv{player.level}",
            f"Difficulty: {difficulty}",
        ]
        for i, line in enumerate(lines):
            text = self.rm.make_text(line, FONT_SIZE_SMALL, WHITE)
            screen.blit(text, (10, y + i * 20))

    def _draw_skills(self, screen, player):
        """绘制技能状态（右下角）"""
        x = SCREEN_WIDTH - 170
        y = SCREEN_HEIGHT - 100

        # 火力强化 J
        j_color = ORANGE if player.fire_buff_active else WHITE
        j_text = self.rm.make_text("Double Fire", FONT_SIZE_SMALL, j_color)
        screen.blit(j_text, (x, y))

        if player.fire_buff_active:
            status = f"Active: {player.fire_buff_timer:.1f}s"
        elif player.fire_buff_cooldown_timer > 0:
            status = f"CD: {player.fire_buff_cooldown_timer:.0f}s"
        else:
            status = "Ready"
        status_surf = self.rm.make_text(status, FONT_SIZE_SMALL, (200, 200, 200))
        screen.blit(status_surf, (x + 10, y + 18))

        # 冷却条
        bar_width = 140
        bar_height = 8
        bar_y = y + 36
        pygame.draw.rect(screen, (40, 40, 40),
                         (x + 10, bar_y, bar_width, bar_height), border_radius=2)
        if player.fire_buff_cooldown_timer > 0 and not player.fire_buff_active:
            ratio = 1 - (player.fire_buff_cooldown_timer / player.fire_buff_cooldown)
            fill = int(bar_width * ratio)
            if fill > 0:
                pygame.draw.rect(screen, ORANGE,
                                 (x + 10, bar_y, fill, bar_height), border_radius=2)
        else:
            pygame.draw.rect(screen, GREEN,
                             (x + 10, bar_y, bar_width, bar_height), border_radius=2)

        # 能量护盾 K
        y2 = y + 50
        k_color = BLUE if player.shield_active else WHITE
        k_text = self.rm.make_text("K Energy Shield", FONT_SIZE_SMALL, k_color)
        screen.blit(k_text, (x, y2))

        if player.shield_active:
            status = f"Active: {player.shield_timer:.1f}s"
        elif player.shield_cooldown_timer > 0:
            status = f"CD: {player.shield_cooldown_timer:.0f}s"
        else:
            status = "Ready"
        status_surf = self.rm.make_text(status, FONT_SIZE_SMALL, (200, 200, 200))
        screen.blit(status_surf, (x + 10, y2 + 18))

        # 冷却条
        bar_y2 = y2 + 36
        pygame.draw.rect(screen, (40, 40, 40),
                         (x + 10, bar_y2, bar_width, bar_height), border_radius=2)
        if player.shield_cooldown_timer > 0 and not player.shield_active:
            ratio = 1 - (player.shield_cooldown_timer / player.shield_cooldown)
            fill = int(bar_width * ratio)
            if fill > 0:
                pygame.draw.rect(screen, BLUE,
                                 (x + 10, bar_y2, fill, bar_height), border_radius=2)
        else:
            pygame.draw.rect(screen, GREEN,
                             (x + 10, bar_y2, bar_width, bar_height), border_radius=2)

    def _draw_shield_status(self, screen, player):
        """绘制护盾状态"""
        text = self.rm.make_text(
            f"Shield Active ({player.shield_hp})", FONT_SIZE_NORMAL, BLUE
        )
        screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2,
                            SCREEN_HEIGHT - 40))

    def _draw_boss_hp_bar(self, screen, boss):
        """绘制Boss血条"""
        bar_width = int(SCREEN_WIDTH * 0.65)
        bar_height = 18
        x = (SCREEN_WIDTH - bar_width) // 2
        y = 70

        # Boss名称
        name_surf = self.rm.make_text(f"{boss.name}", FONT_SIZE_SMALL, WHITE)
        screen.blit(name_surf, (x + bar_width // 2 - name_surf.get_width() // 2, y - 16))

        # 血条背景
        pygame.draw.rect(screen, (40, 40, 40),
                         (x, y, bar_width, bar_height), border_radius=3)

        # 血量
        ratio = boss.hp / boss.max_hp
        color = RED

        fill_width = int(bar_width * ratio)
        pygame.draw.rect(screen, color,
                         (x, y, fill_width, bar_height), border_radius=3)

        # 数字
        hp_text = self.rm.make_text(
            f"{boss.hp} / {boss.max_hp}", FONT_SIZE_SMALL, WHITE
        )
        screen.blit(hp_text, (x + bar_width // 2 - hp_text.get_width() // 2,
                               y + 2))

        # 狂暴提示
        if boss.is_rage and not boss.rage_announced:
            boss.rage_announced = True
            self.add_notification("⚠ Boss Angry!", 2.0, RED)

    def _draw_notifications(self, screen):
        """绘制通知消息"""
        y = SCREEN_HEIGHT // 2 - 40
        for n in self.notifications:
            progress = n["timer"] / max(n["duration"], 0.01)
            alpha = 255
            if progress > 0.8:
                alpha = int(255 * (1 - (progress - 0.8) / 0.2))
            elif progress < 0.2:
                alpha = int(255 * (progress / 0.2))

            text_surf = self.rm.make_text(n["text"], FONT_SIZE_NORMAL, n["color"])
            text_surf.set_alpha(alpha)
            x = SCREEN_WIDTH // 2 - text_surf.get_width() // 2
            screen.blit(text_surf, (x, y))
            y += 30
