import asyncio
import logging
import aiohttp
import blivedm
import blivedm.models.web as web_models

logging.getLogger("blivedm").setLevel(logging.ERROR)

class BilibiliDanmakuClient(blivedm.BaseHandler):
    def __init__(self, room_id: int, sessdata: str, on_danmaku):
        self.room_id = room_id
        self.sessdata = sessdata
        self.on_danmaku_cb = on_danmaku
        self._client = None
        self._session = None

    def _on_danmaku(self, client, message: web_models.DanmakuMessage):
        asyncio.create_task(self.on_danmaku_cb({
            "user_id": str(message.uid),
            "username": message.uname,
            "content": message.msg,
            "room_id": str(self.room_id),
            "message_id": f"dm_{message.uid}_{message.timestamp}"
        }))

    async def start(self):
        jar = aiohttp.CookieJar()
        jar.update_cookies({"SESSDATA": self.sessdata})
        self._session = aiohttp.ClientSession(cookie_jar=jar)

        self._client = blivedm.BLiveClient(
            self.room_id,
            session=self._session
        )
        self._client.set_handler(self)
        self._client.start()
        await self._client.join()

    async def stop(self):
        if self._client:
            await self._client.stop()
        if self._session:
            await self._session.close()
