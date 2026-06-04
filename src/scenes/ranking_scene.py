"""排行榜场景"""

import math
import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, YELLOW, GREEN, GRAY,
    FONT_SIZE_LARGE, FONT_SIZE_NORMAL, FONT_SIZE_SMALL,
)
from src.core.resource_manager import ResourceManager
from src.systems.ranking_system import RankingSystem
from src.ui.button import Button


class RankingScene:
    """排行榜界面"""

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
        self.back_btn = Button(cx, 600, 200, 44, "Back to Menu", action="back")

    def on_enter(self):
        # 重新加载最新排行榜
        self.ranking_system = RankingSystem()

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

        # 标题
        title = self.rm.make_text("Leaderboard", FONT_SIZE_LARGE, WHITE)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 80))

        # 表头
        header_rank = self.rm.make_text("Rank", FONT_SIZE_NORMAL, GRAY)
        header_score = self.rm.make_text("Score", FONT_SIZE_NORMAL, GRAY)
        screen.blit(header_rank, (100, 160))
        screen.blit(header_score, (300, 160))

        # 分割线
        pygame.draw.line(screen, GRAY, (80, 190), (400, 190), 1)

        # 排行数据
        rankings = self.ranking_system.get_rankings()
        if not rankings:
            empty = self.rm.make_text("No records yet", FONT_SIZE_NORMAL, GRAY)
            screen.blit(empty, (SCREEN_WIDTH // 2 - empty.get_width() // 2, 300))
        else:
            for rank, score in rankings:
                y = 200 + (rank - 1) * 50

                # 排名颜色
                rank_color = WHITE
                if rank == 1:
                    rank_color = YELLOW
                elif rank == 2:
                    rank_color = (200, 200, 200)
                elif rank == 3:
                    rank_color = (200, 150, 100)

                rank_text = self.rm.make_text(f"#{rank}", FONT_SIZE_NORMAL, rank_color)
                score_text = self.rm.make_text(str(score), FONT_SIZE_NORMAL, GREEN)
                screen.blit(rank_text, (100, y))
                screen.blit(score_text, (300, y))

                # 背景条
                if rank <= 3:
                    alpha_surf = pygame.Surface((340, 36), pygame.SRCALPHA)
                    alpha_surf.fill((255, 255, 255, 15 if rank == 1 else 8))
                    screen.blit(alpha_surf, (80, y - 4))

        self.back_btn.draw(screen)
