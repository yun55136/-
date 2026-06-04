"""皮肤选择场景"""

import math
import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLUE, GREEN, GRAY,
    FONT_SIZE_LARGE, FONT_SIZE_NORMAL, FONT_SIZE_SMALL,
)
from src.core.resource_manager import ResourceManager
from src.systems.skin_system import SkinSystem
from src.ui.button import Button


class SkinScene:
    """战机仓库 — 皮肤选择"""

    def __init__(self, game):
        self.game = game
        self.rm = ResourceManager()
        self.skin_system = SkinSystem()

        self.anim_time = 0.0
        self.selected_index = 0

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
        self.back_btn = Button(cx, 620, btn_w, btn_h, "Back to Menu", action="back")
        self.select_btn = Button(cx, 570, btn_w, btn_h, "Equip Skin", action="select")

    def on_enter(self):
        skin = self.skin_system.get_current_skin()
        skins = self.skin_system.get_all_skins()
        for i, s in enumerate(skins):
            if s["key"] == skin:
                self.selected_index = i
                break

    def on_exit(self):
        pass

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_btn.handle_event(event):
                self.game.switch_scene("menu")
            if self.select_btn.handle_event(event):
                skins = self.skin_system.get_all_skins()
                if 0 <= self.selected_index < len(skins):
                    key = skins[self.selected_index]["key"]
                    self.skin_system.set_skin(key)

        if event.type == pygame.KEYDOWN:
            skins = self.skin_system.get_all_skins()
            if event.key == pygame.K_LEFT:
                self.selected_index = (self.selected_index - 1) % len(skins)
            elif event.key == pygame.K_RIGHT:
                self.selected_index = (self.selected_index + 1) % len(skins)
            elif event.key == pygame.K_RETURN:
                if 0 <= self.selected_index < len(skins):
                    key = skins[self.selected_index]["key"]
                    self.skin_system.set_skin(key)
            elif event.key == pygame.K_ESCAPE:
                self.game.switch_scene("menu")

    def update(self, dt):
        self.anim_time += dt
        mouse_pos = pygame.mouse.get_pos()
        self.back_btn.update(mouse_pos)
        self.select_btn.update(mouse_pos)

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
        title = self.rm.make_text("Hangar", FONT_SIZE_LARGE, WHITE)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 80))

        # 皮肤展示
        skins = self.skin_system.get_all_skins()
        card_w = 120
        total_w = card_w * len(skins) + 20 * (len(skins) - 1)
        start_x = (SCREEN_WIDTH - total_w) // 2

        for i, skin_info in enumerate(skins):
            x = start_x + i * (card_w + 20)
            y = 180

            # 卡片背景
            is_selected = i == self.selected_index
            is_current = skin_info["is_current"]
            card_color = (60, 120, 200) if is_selected else (30, 30, 50)
            border_color = GREEN if is_current else (BLUE if is_selected else GRAY)

            pygame.draw.rect(screen, card_color,
                             (x, y, card_w, 200), border_radius=10)
            pygame.draw.rect(screen, border_color,
                             (x, y, card_w, 200), 2, border_radius=10)

            # 皮肤图片预览
            img_key = f"player_{skin_info['key']}"
            img = self.rm.get_image(img_key)
            if img:
                preview = pygame.transform.scale(img, (64, 72))
                screen.blit(preview, (x + card_w // 2 - 32, y + 30))

            # 皮肤名称
            name = self.rm.make_text(skin_info["name"], FONT_SIZE_SMALL, WHITE)
            screen.blit(name, (x + card_w // 2 - name.get_width() // 2, y + 120))

            # 状态
            if is_current:
                status = self.rm.make_text("Equipped", 14, GREEN)
            elif is_selected:
                status = self.rm.make_text("Selected", 14, BLUE)
            else:
                status = self.rm.make_text("Click to Select", 14, GRAY)
            screen.blit(status, (x + card_w // 2 - status.get_width() // 2, y + 150))

        # 操作提示
        tip = self.rm.make_text("<- -> Select  Enter Equip  ESC Back", FONT_SIZE_SMALL, GRAY)
        screen.blit(tip, (SCREEN_WIDTH // 2 - tip.get_width() // 2, 520))

        # 按钮
        self.select_btn.draw(screen)
        self.back_btn.draw(screen)
