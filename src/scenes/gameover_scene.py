"""游戏结束/结算场景"""

import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, GREEN, RED, YELLOW, GRAY,
    FONT_SIZE_LARGE, FONT_SIZE_NORMAL, FONT_SIZE_SMALL,
)
from src.core.resource_manager import ResourceManager
from src.systems.ranking_system import RankingSystem
from src.ui.button import Button


class GameOverScene:
    """游戏结束界面"""

    def __init__(self, game):
        self.game = game
        self.rm = ResourceManager()
        self.ranking_system = RankingSystem()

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
        btn_w, btn_h = 200, 44
        self.buttons = [
            Button(cx, 520, btn_w, btn_h, "Play Again", action="restart"),
            Button(cx, 580, btn_w, btn_h, "Main Menu", action="menu"),
        ]

    def on_enter(self):
        # 重新加载排行榜
        self.ranking_system = RankingSystem()
        self.score = self.game.last_score

    def on_exit(self):
        pass

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for btn in self.buttons:
                if btn.handle_event(event):
                    if btn.action == "restart":
                        self.game.switch_scene("game")
                    elif btn.action == "menu":
                        self.game.switch_scene("menu")

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.game.switch_scene("game")
            elif event.key == pygame.K_ESCAPE:
                self.game.switch_scene("menu")

    def update(self, dt):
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

        # 结果标题
        if self.score > 0 and self.ranking_system.is_high_score(self.score):
            title = self.rm.make_text("New Record!", FONT_SIZE_LARGE, YELLOW)
        else:
            title = self.rm.make_text("Game Over", FONT_SIZE_LARGE, RED)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 60))

        # 分数
        score_text = self.rm.make_text(
            f"Final Score: {self.score}", FONT_SIZE_NORMAL, WHITE
        )
        screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 130))

        # 排行榜
        rank_title = self.rm.make_text("Leaderboard", FONT_SIZE_NORMAL, GRAY)
        screen.blit(rank_title, (SCREEN_WIDTH // 2 - rank_title.get_width() // 2, 190))

        rankings = self.ranking_system.get_rankings()
        if rankings:
            for rank, score in rankings:
                y = 230 + (rank - 1) * 36
                rank_color = WHITE
                if rank == 1:
                    rank_color = YELLOW
                elif rank == 2:
                    rank_color = (200, 200, 200)
                elif rank == 3:
                    rank_color = (200, 150, 100)

                # 高亮当前分数
                if score == self.score and self.score > 0:
                    bg = pygame.Surface((300, 28), pygame.SRCALPHA)
                    bg.fill((255, 255, 255, 25))
                    screen.blit(bg, (SCREEN_WIDTH // 2 - 150, y - 2))

                rank_text = self.rm.make_text(f"#{rank}", FONT_SIZE_SMALL, rank_color)
                score_text = self.rm.make_text(str(score), FONT_SIZE_SMALL, GREEN)
                screen.blit(rank_text, (SCREEN_WIDTH // 2 - 130, y))
                screen.blit(score_text, (SCREEN_WIDTH // 2 + 50, y))

        # 操作提示
        tip = self.rm.make_text("Enter Play Again  ESC Main Menu", 14, GRAY)
        screen.blit(tip, (SCREEN_WIDTH // 2 - tip.get_width() // 2, 470))

        # 按钮
        for btn in self.buttons:
            btn.draw(screen)
