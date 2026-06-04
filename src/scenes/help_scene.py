"""游戏说明场景"""

import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLUE, ORANGE, GRAY,
    FONT_SIZE_LARGE, FONT_SIZE_NORMAL, FONT_SIZE_SMALL,
)
from src.core.resource_manager import ResourceManager
from src.ui.button import Button


class HelpScene:
    """游戏说明界面"""

    def __init__(self, game):
        self.game = game
        self.rm = ResourceManager()

        # 背景图
        self.bg_image = self.rm.get_image("background")
        if self.bg_image:
            orig_w, orig_h = self.bg_image.get_size()
            scale = SCREEN_WIDTH / orig_w
            new_h = int(orig_h * scale)
            self.bg_image = pygame.transform.scale(self.bg_image, (SCREEN_WIDTH, new_h))
            self.bg_height = new_h
        else:
            self.bg_height = SCREEN_HEIGHT
        self.bg_scroll = 0.0

        cx = SCREEN_WIDTH // 2
        self.back_btn = Button(cx, 640, 200, 44, "Back to Menu", action="back")

        self.help_lines = [
            ("Controls", BLUE, FONT_SIZE_LARGE),
            ("", WHITE, FONT_SIZE_SMALL),
            ("WASD / Arrow Keys — Move", WHITE, FONT_SIZE_NORMAL),
            ("J — Fire Boost (2x attack speed, 6s, CD 20s)", ORANGE, FONT_SIZE_SMALL),
            ("K — Energy Shield (Absorb 100 dmg, 10s, CD 20s)", BLUE, FONT_SIZE_SMALL),
            ("ESC — Pause Game", WHITE, FONT_SIZE_SMALL),
            ("", WHITE, FONT_SIZE_SMALL),
            ("Rules", BLUE, FONT_SIZE_LARGE),
            ("", WHITE, FONT_SIZE_SMALL),
            ("Destroy enemies to earn points; Boss appears at target score", WHITE, FONT_SIZE_SMALL),
            ("Defeating a Boss restores 50% HP and levels you up", WHITE, FONT_SIZE_SMALL),
            ("Defeat all Bosses to win the game", WHITE, FONT_SIZE_SMALL),
            ("Game over when HP reaches zero", WHITE, FONT_SIZE_SMALL),
            ("", WHITE, FONT_SIZE_SMALL),
            ("Enemy Types", BLUE, FONT_SIZE_LARGE),
            ("", WHITE, FONT_SIZE_SMALL),
            ("Scout 50pts — Fast rammer", (255, 100, 100), FONT_SIZE_SMALL),
            ("Shooter 80pts — Ranged attacker", (255, 180, 100), FONT_SIZE_SMALL),
            ("Tank 200pts — High HP", (180, 100, 100), FONT_SIZE_SMALL),
            ("Boss — Powerful skill-based enemy", (255, 60, 60), FONT_SIZE_SMALL),
        ]

    def on_enter(self):
        pass

    def on_exit(self):
        pass

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_btn.handle_event(event):
                self.game.switch_scene("menu")
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.switch_scene("menu")

    def update(self, dt):
        mouse_pos = pygame.mouse.get_pos()
        self.back_btn.update(mouse_pos)

        # 背景滚动
        if self.bg_image:
            self.bg_scroll += 1.5 * dt * 60
            if self.bg_scroll >= self.bg_height:
                self.bg_scroll -= self.bg_height

    def draw(self, screen):
        # 滚动背景
        if self.bg_image:
            y1 = -self.bg_scroll
            screen.blit(self.bg_image, (0, int(y1)))
            y2 = y1 + self.bg_height
            if y2 < SCREEN_HEIGHT:
                screen.blit(self.bg_image, (0, int(y2)))
        else:
            screen.fill((10, 10, 30))

        # 暗色遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 80))
        screen.blit(overlay, (0, 0))

        y = 40
        for text, color, size in self.help_lines:
            if not text:
                y += 8
                continue
            surf = self.rm.make_text(text, size, color)
            if size == FONT_SIZE_LARGE:
                # 标题居中
                x = SCREEN_WIDTH // 2 - surf.get_width() // 2
            else:
                x = 40
            screen.blit(surf, (x, y))
            y += size + 6

        self.back_btn.draw(screen)
