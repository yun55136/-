"""皮肤系统 — 管理玩家皮肤选择和配置"""

import json
import os
from src.core.settings import SKINS, SKIN_NAMES


class SkinSystem:
    """皮肤管理"""

    def __init__(self, config_path: str = "data/player_config.json"):
        self.config_path = config_path
        self.available_skins = list(SKINS)
        self.current_skin = "blue"
        self._load()

    def _load(self):
        """加载皮肤配置"""
        if not os.path.exists(self.config_path):
            self._save()
            return

        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                skin = data.get("current_skin", "blue")
                if skin in self.available_skins:
                    self.current_skin = skin
        except (json.JSONDecodeError, FileNotFoundError):
            self._save()

    def _save(self):
        """保存皮肤配置"""
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump({"current_skin": self.current_skin}, f,
                      ensure_ascii=False, indent=2)

    def set_skin(self, skin: str) -> bool:
        """设置当前皮肤，返回是否成功"""
        if skin in self.available_skins:
            self.current_skin = skin
            self._save()
            return True
        return False

    def get_current_skin(self) -> str:
        return self.current_skin

    def get_skin_name(self, skin: str | None = None) -> str:
        """获取皮肤显示名称"""
        s = skin or self.current_skin
        return SKIN_NAMES.get(s, s)

    def get_all_skins(self) -> list[dict]:
        """获取所有皮肤信息"""
        return [
            {
                "key": s,
                "name": SKIN_NAMES.get(s, s),
                "is_current": s == self.current_skin,
            }
            for s in self.available_skins
        ]
