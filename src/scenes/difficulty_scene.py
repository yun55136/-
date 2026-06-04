"""难度选择场景"""

import math
import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, GREEN, YELLOW, RED, BLUE, GRAY,
    FONT_SIZE_LARGE, FONT_SIZE_NORMAL, FONT_SIZE_SMALL,
    DIFFICULTY_EASY, DIFFICULTY_NORMAL, DIFFICULTY_HARD,
)
from src.core.resource_manager import ResourceManager
from src.ui.button import Button


class DifficultyScene:
    """难度选择界面"""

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
        btn_w, btn_h = 240, 50

        self.buttons = [
            Button(cx, 260, btn_w, btn_h, "Easy", text_color=GREEN,
                   action="easy"),
            Button(cx, 330, btn_w, btn_h, "Normal", text_color=YELLOW,
                   action="normal"),
            Button(cx, 400, btn_w, btn_h, "Hard", text_color=RED,
                   action="hard"),
            Button(cx, 490, btn_w, btn_h, "Back to Menu", action="back"),
        ]

        # 说明文字
        self.descriptions = {
            "easy": "Small Boss · Win on defeat · Boss at: 3000 pts",
            "normal": "Small + Medium Boss · Triggers at 4000/10000",
            "hard": "Small + Medium + Large Boss · Triggers at 5000/12000/25000",
        }
        self.hovered_action = None

    def on_enter(self):
        pass

    def on_exit(self):
        pass

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for btn in self.buttons:
                if btn.handle_event(event):
                    if btn.action in ("easy", "normal", "hard"):
                        diff_map = {
                            "easy": DIFFICULTY_EASY,
                            "normal": DIFFICULTY_NORMAL,
                            "hard": DIFFICULTY_HARD,
                        }
                        self.game.difficulty = diff_map[btn.action]
                        self.game.switch_scene("game")
                    elif btn.action == "back":
                        self.game.switch_scene("menu")

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.switch_scene("menu")

    def update(self, dt):
        mouse_pos = pygame.mouse.get_pos()
        self.hovered_action = None
        for btn in self.buttons:
            btn.update(mouse_pos)
            if btn.hovered and btn.action in self.descriptions:
                self.hovered_action = btn.action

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

        # 标题
        title = self.rm.make_text("Select Difficulty", FONT_SIZE_LARGE, WHITE)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 100))

        # 按钮
        for btn in self.buttons:
            btn.draw(screen)

        # 难度说明
        if self.hovered_action:
            desc = self.rm.make_text(
                self.descriptions[self.hovered_action], FONT_SIZE_SMALL, GRAY
            )
            screen.blit(desc, (SCREEN_WIDTH // 2 - desc.get_width() // 2, 440))
