"""碰撞系统 — 统一管理所有碰撞检测"""

import pygame
from src.entities.explosion import Explosion


class CollisionSystem:
    """碰撞检测和处理"""

    def __init__(self):
        self.events: list[dict] = []  # 碰撞事件队列

    def update(self, player, enemies: pygame.sprite.Group,
               boss, player_bullets: pygame.sprite.Group,
               enemy_bullets: pygame.sprite.Group,
               explosions: pygame.sprite.Group,
               score_system) -> list[dict]:
        """执行所有碰撞检测，返回事件列表"""
        events = []

        # 1. 玩家子弹 vs 普通敌人
        hits = pygame.sprite.groupcollide(
            enemies, player_bullets, False, True
        )
        for enemy, bullets in hits.items():
            total_damage = sum(b.damage for b in bullets)
            if enemy.take_damage(total_damage):
                score_system.add_score(enemy.score)
                self._spawn_explosion(enemy.rect.centerx, enemy.rect.centery,
                                      0.8, explosions)
                enemy.kill()
                events.append({"type": "enemy_killed", "enemy_type": enemy.enemy_type,
                               "score": enemy.score})
            else:
                self._spawn_explosion(enemy.rect.centerx, enemy.rect.centery,
                                      0.4, explosions)

        # 2. 玩家子弹 vs Boss
        if boss and boss.hp > 0:
            hits = pygame.sprite.spritecollide(boss, player_bullets, True)
            if hits:
                total_damage = sum(b.damage for b in hits)
                boss.take_damage(total_damage)
                self._spawn_explosion(
                    boss.rect.centerx + pygame.time.get_ticks() % 40 - 20,
                    boss.rect.centery + pygame.time.get_ticks() % 30 - 15,
                    0.5, explosions
                )
                if boss.hp <= 0:
                    score_system.add_score(boss.score)
                    self._spawn_explosion(boss.rect.centerx, boss.rect.centery,
                                          2.0, explosions)
                    boss.kill()
                    events.append({"type": "boss_killed", "boss_type": boss.boss_type,
                                   "score": boss.score})

        # 3. 敌方子弹 vs 玩家
        if player.is_alive:
            hits = pygame.sprite.spritecollide(player, enemy_bullets, True)
            for bullet in hits:
                if player.take_damage(bullet.damage):
                    self._spawn_explosion(player.rect.centerx, player.rect.centery,
                                          1.2, explosions)
                    player.kill()
                    events.append({"type": "player_killed"})

        # 4. 玩家 vs 敌人（身体碰撞）
        if player.is_alive:
            hits = pygame.sprite.spritecollide(player, enemies, False)
            for enemy in hits:
                if player.take_damage(15):
                    self._spawn_explosion(player.rect.centerx, player.rect.centery,
                                          1.2, explosions)
                    player.kill()
                    events.append({"type": "player_killed"})
                self._spawn_explosion(enemy.rect.centerx, enemy.rect.centery,
                                      0.8, explosions)
                enemy.kill()
                events.append({"type": "enemy_killed", "enemy_type": enemy.enemy_type,
                               "score": 0})

        # 5. 玩家 vs Boss（身体碰撞）
        if boss and boss.hp > 0 and player.is_alive:
            if player.rect.colliderect(boss.rect):
                if player.take_damage(30):
                    self._spawn_explosion(player.rect.centerx, player.rect.centery,
                                          1.2, explosions)
                    player.kill()
                    events.append({"type": "player_killed"})

        # 6. 激光碰撞
        if boss and boss.hp > 0 and player.is_alive:
            laser_rects = boss.get_laser_rects()
            for lr in laser_rects:
                if player.rect.colliderect(lr):
                    if player.take_damage(30):
                        self._spawn_explosion(player.rect.centerx, player.rect.centery,
                                              1.2, explosions)
                        player.kill()
                        events.append({"type": "player_killed"})

        return events

    def _spawn_explosion(self, x: float, y: float, scale: float,
                         group: pygame.sprite.Group):
        """生成爆炸特效"""
        exp = Explosion(x, y, scale)
        group.add(exp)
