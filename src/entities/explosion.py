"""爆炸特效实体"""

import pygame
from src.core.resource_manager import ResourceManager


class Explosion(pygame.sprite.Sprite):
    """爆炸动画（精灵表帧动画）"""

    def __init__(self, x: float, y: float, scale: float = 1.0):
        super().__init__()
        self.rm = ResourceManager()

        img = self.rm.get_image("explosion")
        if img:
            orig_w, orig_h = img.get_size()
            # 精灵表：1414x176, 每帧 176x176, 共8帧
            frame_w = orig_h  # 正方形帧，宽度=高度
            self.frame_count = orig_w // frame_w
            self.frames = []
            for i in range(self.frame_count):
                frame = img.subsurface((i * frame_w, 0, frame_w, frame_w))
                # 缩放
                target_size = int(frame_w * scale * 0.5)
                frame = pygame.transform.scale(frame, (target_size, target_size))
                self.frames.append(frame)
        else:
            # 回退
            s = int(48 * scale)
            self.frames = []
            surf = pygame.Surface((s, s), pygame.SRCALPHA)
            surf.fill((255, 200, 0))
            self.frames.append(surf)
            self.frame_count = 1

        self.current_frame = 0
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=(x, y))
        self.lifetime = 0.5
        self.timer = 0.0
        self.frame_timer = 0.0
        self.frame_duration = 0.06  # 每帧约60ms

    def update(self, dt: float):
        """更新爆炸动画"""
        self.timer += dt
        if self.timer >= self.lifetime:
            self.kill()
            return

        # 帧动画
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer -= self.frame_duration
            self.current_frame += 1
            if self.current_frame >= self.frame_count:
                self.current_frame = self.frame_count - 1  # 停在最后一帧

        self.image = self.frames[self.current_frame]

        # 淡出
        progress = self.timer / self.lifetime
        alpha = int(255 * (1 - progress))
        self.image.set_alpha(alpha)
