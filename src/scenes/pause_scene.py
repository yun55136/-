"""暂停场景 — 覆盖在游戏场景之上"""

import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, GRAY,
    FONT_SIZE_LARGE, FONT_SIZE_NORMAL,
    OVERLAY,
)
from src.core.resource_manager import ResourceManager
from src.ui.button import Button


class PauseScene:
    """暂停菜单"""

    def __init__(self, game):
        self.game = game
        self.rm = ResourceManager()
        self.screenshot = None  # 保存游戏画面截图

        cx = SCREEN_WIDTH // 2
        btn_w, btn_h = 200, 44
        self.buttons = [
            Button(cx, 330, btn_w, btn_h, "Resume", action="resume"),
            Button(cx, 390, btn_w, btn_h, "Restart", action="restart"),
            Button(cx, 450, btn_w, btn_h, "Main Menu", action="menu"),
            Button(cx, 510, btn_w, btn_h, "Quit Game", action="quit"),
        ]

        self.show_quit_confirm = False
        cx2 = SCREEN_WIDTH // 2
        self.confirm_yes = Button(cx2 - 70, 480, 110, 40, "Yes", action="quit_yes",
                                  bg_color=(180, 40, 40), hover_color=(220, 60, 60))
        self.confirm_no = Button(cx2 + 70, 480, 110, 40, "No", action="quit_no")

    def set_screenshot(self, surface):
        """保存游戏画面截图"""
        self.screenshot = surface.copy()

    def on_enter(self):
        self.show_quit_confirm = False

    def on_exit(self):
        pass

    def handle_event(self, event):
        if self.show_quit_confirm:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.confirm_yes.handle_event(event):
                    self.game.running = False
                if self.confirm_no.handle_event(event):
                    self.show_quit_confirm = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_n:
                    self.show_quit_confirm = False
                elif event.key == pygame.K_y:
                    self.game.running = False
            return

        if event.type == pygame.MOUSEBUTTONDOWN:
            for btn in self.buttons:
                if btn.handle_event(event):
                    if btn.action == "resume":
                        if hasattr(self.game.scenes.get("game", None), "mark_resume"):
                            self.game.scenes["game"].mark_resume()
                        self.game.switch_scene("game")
                    elif btn.action == "restart":
                        self.game.switch_scene("game")
                    elif btn.action == "menu":
                        self.game.switch_scene("menu")
                    elif btn.action == "quit":
                        self.show_quit_confirm = True

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if hasattr(self.game.scenes.get("game", None), "mark_resume"):
                    self.game.scenes["game"].mark_resume()
                self.game.switch_scene("game")
            elif event.key == pygame.K_1:
                if hasattr(self.game.scenes.get("game", None), "mark_resume"):
                    self.game.scenes["game"].mark_resume()
                self.game.switch_scene("game")
            elif event.key == pygame.K_2:
                self.game.switch_scene("game")
            elif event.key == pygame.K_3:
                self.game.switch_scene("menu")
            elif event.key == pygame.K_4:
                self.show_quit_confirm = True

    def update(self, dt):
        mouse_pos = pygame.mouse.get_pos()
        if self.show_quit_confirm:
            self.confirm_yes.update(mouse_pos)
            self.confirm_no.update(mouse_pos)
        else:
            for btn in self.buttons:
                btn.update(mouse_pos)

    def draw(self, screen):
        """绘制暂停界面（直接绘制到屏幕，覆盖游戏画面）"""
        # 先绘制游戏画面截图作为背景
        if self.screenshot:
            screen.blit(self.screenshot, (0, 0))

        # 半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(153)  # 60%
        screen.blit(overlay, (0, 0))

        # 标题
        title = self.rm.make_text("Paused", FONT_SIZE_LARGE, WHITE)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 180))

        if self.show_quit_confirm:
            confirm_text = self.rm.make_text("Quit the game?", FONT_SIZE_NORMAL, WHITE)
            screen.blit(confirm_text, (SCREEN_WIDTH // 2 - confirm_text.get_width() // 2, 400))
            self.confirm_yes.draw(screen)
            self.confirm_no.draw(screen)
            hint = self.rm.make_text("Y / N", 14, GRAY)
            screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, 530))
        else:
            for btn in self.buttons:
                btn.draw(screen)

            # 快捷键提示
            shortcuts = [
                "ESC — Resume",
                "1 — Resume",
                "2 — Restart",
                "3 — Main Menu",
                "4 — Quit Game",
            ]
            y = 560
            for s in shortcuts:
                t = self.rm.make_text(s, 14, GRAY)
                screen.blit(t, (SCREEN_WIDTH // 2 - t.get_width() // 2, y))
                y += 18
