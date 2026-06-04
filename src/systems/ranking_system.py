"""排行榜系统 — 管理本地排行榜JSON文件"""

import json
import os
from src.core.settings import RANKING_MAX_ENTRIES


class RankingSystem:
    """排行榜管理"""

    def __init__(self, filepath: str = "data/ranking.json"):
        self.filepath = filepath
        self.scores: list[int] = []
        self._load()

    def _load(self):
        """从文件加载排行榜"""
        if not os.path.exists(self.filepath):
            self.scores = []
            return

        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.scores = sorted(data, reverse=True)[:RANKING_MAX_ENTRIES]
        except (json.JSONDecodeError, FileNotFoundError):
            self.scores = []

    def _save(self):
        """保存排行榜到文件"""
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.scores, f, ensure_ascii=False, indent=2)

    def add_score(self, score: int) -> int | None:
        """
        添加分数，返回排名(1-based)或None
        """
        if score <= 0:
            return None

        self.scores.append(score)
        self.scores.sort(reverse=True)
        self.scores = self.scores[:RANKING_MAX_ENTRIES]
        self._save()

        if score in self.scores:
            return self.scores.index(score) + 1
        return None

    def get_rankings(self) -> list[tuple[int, int]]:
        """返回 [(排名, 分数), ...]"""
        return [(i + 1, s) for i, s in enumerate(self.scores)]

    def is_high_score(self, score: int) -> bool:
        """检查是否进入排行榜"""
        if len(self.scores) < RANKING_MAX_ENTRIES:
            return True
        return score > min(self.scores) if self.scores else True
