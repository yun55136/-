"""主菜单场景"""

import math
import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLUE, GRAY,
    FONT_SIZE_LARGE, FONT_SIZE_HUGE,
)
from src.core.resource_manager import ResourceManager
from src.ui.button import Button


class MenuScene:
    """主菜单"""

    def __init__(self, game):
        self.game = game
        self.rm = ResourceManager()

        # 按钮
        btn_w, btn_h = 200, 44
        cx = SCREEN_WIDTH // 2
        self.buttons = [
            Button(cx, 310, btn_w, btn_h, "Start Game", action="difficulty"),
            Button(cx, 370, btn_w, btn_h, "Skin", action="skin"),
            Button(cx, 430, btn_w, btn_h, "Ranking", action="ranking"),
            Button(cx, 490, btn_w, btn_h, "How to Play", action="help"),
            Button(cx, 550, btn_w, btn_h, "Quit", action="quit"),
        ]

        self.anim_time = 0.0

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

    def on_enter(self):
        self.rm.play_music("bgm.mp3", loops=-1, volume=0.4)

    def on_exit(self):
        pass

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for btn in self.buttons:
                if btn.handle_event(event):
                    if btn.action == "difficulty":
                        self.game.switch_scene("difficulty")
                    elif btn.action == "skin":
                        self.game.switch_scene("skin")
                    elif btn.action == "ranking":
                        self.game.switch_scene("ranking")
                    elif btn.action == "help":
                        self.game.switch_scene("help")
                    elif btn.action == "quit":
                        self.game.running = False

        # 键盘快捷键
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.game.switch_scene("difficulty")
            elif event.key == pygame.K_ESCAPE:
                self.game.running = False

    def update(self, dt):
        self.anim_time += dt
        mouse_pos = pygame.mouse.get_pos()
        for btn in self.buttons:
            btn.update(mouse_pos)

        # 背景滚动
        if self.bg_image:
            self.bg_scroll += 1.5 * dt * 60
            if self.bg_scroll >= self.bg_height:
                self.bg_scroll -= self.bg_height

    def draw(self, screen):
        # 滚动背景
        self._draw_background(screen)

        # 半透明暗色遮罩，让UI更清晰
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 80))
        screen.blit(overlay, (0, 0))

        # 标题
        title = self.rm.make_text("AIR COMBAT", FONT_SIZE_HUGE, BLUE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        # 标题浮动效果
        offset = math.sin(self.anim_time * 2) * 8
        title_rect.y += int(offset)
        screen.blit(title, title_rect)

        # 按钮
        for btn in self.buttons:
            btn.draw(screen)

        # 底部提示
        tip = self.rm.make_text("Press Enter to Start | ESC to Quit", 14, GRAY)
        screen.blit(tip, (SCREEN_WIDTH // 2 - tip.get_width() // 2,
                           SCREEN_HEIGHT - 40))

    def _draw_background(self, screen):
        """绘制滚动背景图"""
        if self.bg_image:
            y1 = -self.bg_scroll
            screen.blit(self.bg_image, (0, int(y1)))
            y2 = y1 + self.bg_height
            if y2 < SCREEN_HEIGHT:
                screen.blit(self.bg_image, (0, int(y2)))
        else:
            screen.fill((10, 10, 30))
