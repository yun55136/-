"""按钮UI组件"""

import pygame
from src.core.resource_manager import ResourceManager
from src.core.settings import WHITE, GRAY, DARK_GRAY


class Button:
    """通用按钮"""

    def __init__(self, x: float, y: float, width: float, height: float,
                 text: str, font_size: int = 22,
                 text_color: tuple = WHITE,
                 bg_color: tuple = DARK_GRAY,
                 hover_color: tuple = (80, 80, 80),
                 action: str = ""):
        self.rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        self.text = text
        self.font_size = font_size
        self.text_color = text_color
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.action = action
        self.hovered = False
        self.enabled = True

        self.rm = ResourceManager()

    def update(self, mouse_pos: tuple[int, int]):
        """更新悬停状态"""
        self.hovered = self.rect.collidepoint(mouse_pos) and self.enabled

    def handle_event(self, event: pygame.event.Event) -> bool:
        """处理鼠标事件，返回是否被点击"""
        if not self.enabled:
            return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def draw(self, screen: pygame.Surface):
        """绘制按钮"""
        # 背景
        color = self.hover_color if self.hovered else self.bg_color
        pygame.draw.rect(screen, color, self.rect, border_radius=6)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=6)

        # 悬停时放大
        if self.hovered:
            draw_rect = self.rect.inflate(6, 4)
            pygame.draw.rect(screen, color, draw_rect, border_radius=6)
            pygame.draw.rect(screen, WHITE, draw_rect, 2, border_radius=6)
        else:
            draw_rect = self.rect

        # 文本
        text_surf = self.rm.make_text(self.text, self.font_size, self.text_color)
        text_rect = text_surf.get_rect(center=draw_rect.center)
        screen.blit(text_surf, text_rect)
