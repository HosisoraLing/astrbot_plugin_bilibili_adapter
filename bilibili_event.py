from astrbot.api.event import AstrMessageEvent, MessageChain
from astrbot.api.message_components import Plain

class BilibiliPlatformEvent(AstrMessageEvent):
    def __init__(self, message_str, message_obj, platform_meta, session_id, client):
        super().__init__(message_str, message_obj, platform_meta, session_id)
        self.client = client

    async def send(self, message: MessageChain):
        # B站弹幕平台只读，不支持反向发送
        return await super().send(message)
