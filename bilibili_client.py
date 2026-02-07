import asyncio
import logging

import aiohttp
import blivedm
import blivedm.models.web as web_models
import blivedm.utils

logger = logging.getLogger(__name__)
logging.getLogger("blivedm").setLevel(logging.ERROR)


class BilibiliDanmakuHandler(blivedm.BaseHandler):
    def __init__(self, room_id: int, on_danmaku):
        self._room_id = room_id
        self._on_danmaku_cb = on_danmaku

    def _on_danmaku(self, client, message: web_models.DanmakuMessage):
        asyncio.create_task(self._on_danmaku_cb({
            "user_id": str(message.uid),
            "username": message.uname,
            "content": message.msg,
            "room_id": str(self._room_id),
            "message_id": f"dm_{message.uid}_{message.timestamp}"
        }))


class BilibiliDanmakuClient:
    def __init__(self, room_id: int, sessdata: str, on_danmaku):
        self.room_id = room_id
        self.sessdata = sessdata
        self.on_danmaku_cb = on_danmaku
        self._client = None
        self._session = None
        self._stop_event = asyncio.Event()
        self._handler = BilibiliDanmakuHandler(room_id, on_danmaku)

    async def start(self):
        jar = None
        if self.sessdata:
            jar = aiohttp.CookieJar()
            jar.update_cookies({"SESSDATA": self.sessdata})
        self._session = aiohttp.ClientSession(
            cookie_jar=jar,
            headers={"User-Agent": blivedm.utils.USER_AGENT},
        )

        while not self._stop_event.is_set():
            self._client = blivedm.BLiveClient(
                self.room_id,
                session=self._session
            )
            self._client.set_handler(self._handler)
            try:
                self._client.start()
                await self._client.join()
            except Exception as exc:
                logger.warning("[Bilibili] 直播弹幕连接异常，将在 5 秒后重试: %s", exc)
            finally:
                if self._client:
                    await self._client.stop()
                    self._client = None

            if not self._stop_event.is_set():
                await asyncio.sleep(5)

    async def stop(self):
        self._stop_event.set()
        if self._client:
            await self._client.stop()
        if self._session:
            await self._session.close()
