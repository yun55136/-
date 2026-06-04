"""分数系统"""


class ScoreSystem:
    """管理游戏分数"""

    def __init__(self):
        self.score: int = 0

    def add_score(self, points: int):
        """增加分数"""
        self.score += points

    def reset(self):
        """重置分数"""
        self.score = 0

    def get_score(self) -> int:
        return self.score
