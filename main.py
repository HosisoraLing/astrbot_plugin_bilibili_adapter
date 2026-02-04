import asyncio
import os

from astrbot.api.platform import (
    Platform,
    AstrBotMessage,
    MessageMember,
    PlatformMetadata,
    MessageType,
    register_platform_adapter,
)
from astrbot.api.message_components import Plain
from astrbot.core.platform.astr_message_event import MessageSesion
from astrbot import logger

from .bilibili_client import BilibiliDanmakuClient
from .bilibili_event import BilibiliPlatformEvent


@register_platform_adapter(
    "bilibili_danmaku",
    "Bilibili 直播弹幕",
    default_config_tmpl={}
)
class BilibiliDanmakuAdapter(Platform):

    def __init__(self, platform_config: dict, platform_settings: dict, event_queue: asyncio.Queue):
        super().__init__(event_queue)
        self.config = self._load_config()
        self.settings = platform_settings

    def _load_config(self) -> dict:
        """从 config.yaml 加载配置"""
        config_path = os.path.join(os.path.dirname(__file__), "config.yaml")
        config = {"room_id": 22900497, "sessdata": ""}

        try:
            with open(config_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        if ":" in line:
                            key, value = line.split(":", 1)
                            key = key.strip()
                            value = value.strip().strip("'\"")
                            if key == "room_id":
                                config["room_id"] = int(value)
                            elif key == "sessdata":
                                config["sessdata"] = value
        except FileNotFoundError:
            logger.error(f"[Bilibili] 配置文件不存在: {config_path}")
        except Exception as e:
            logger.error(f"[Bilibili] 读取配置文件失败: {e}")

        return config

    def meta(self) -> PlatformMetadata:
        return PlatformMetadata(
            "bilibili_danmaku",
            "Bilibili 直播弹幕"
        )

    async def send_by_session(self, session: MessageSesion, message_chain):
        """
        B站弹幕不支持回发，这里直接忽略
        """
        return

    async def run(self):
        async def on_danmaku(data: dict):
            abm = await self.convert_message(data)
            await self.handle_msg(abm)

        self.client = BilibiliDanmakuClient(
            room_id=int(self.config["room_id"]),
            sessdata=self.config["sessdata"],
            on_danmaku=on_danmaku
        )

        logger.info(f"[Bilibili] 开始监听直播间 {self.config['room_id']}")
        await self.client.start()

    async def convert_message(self, data: dict) -> AstrBotMessage:
        abm = AstrBotMessage()

        abm.type = MessageType.GROUP_MESSAGE
        abm.group_id = f"bilibili_room_{data['room_id']}"
        abm.session_id = data["user_id"]
        abm.self_id = "bilibili_danmaku_bot"
        abm.message_id = data["message_id"]

        abm.message_str = data["content"]
        abm.message = [Plain(text=data["content"])]

        abm.sender = MessageMember(
            user_id=data["user_id"],
            nickname=data["username"]
        )

        abm.raw_message = data
        return abm

    async def handle_msg(self, message: AstrBotMessage):
        event = BilibiliPlatformEvent(
            message_str=message.message_str,
            message_obj=message,
            platform_meta=self.meta(),
            session_id=message.session_id,
            client=self.client
        )
        self.commit_event(event)
