import asyncio
import logging

import aiohttp

from html_parser import HTMLParser

logger = logging.getLogger(__name__)

logging.basicConfig(
    filename="async_crawler.log",
    encoding="utf-8",
    filemode="a",
    format="%(asctime)s,%(msecs)03d %(name)s %(levelname)s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    level=logging.DEBUG,
)


class AsyncCrawler:
    def __init__(self, max_concurrent: int = 10):
        self.max_concurrent = max_concurrent
        self._session: aiohttp.ClientSession | None = None

    async def __aenter__(self):
        timeout = aiohttp.ClientTimeout(
            total=180, connect=30, sock_connect=30, sock_read=30
        )
        connector = aiohttp.TCPConnector(ssl=False, limit=self.max_concurrent)
        self._session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
        )
        return self

    async def fetch_urls(self, urls: list[str]) -> dict[str, str | None]:
        results = await asyncio.gather(*(self.fetch_url(url) for url in urls))
        return dict(zip(urls, results))

    async def fetch_url(self, url: str) -> str | None:
        try:
            logger.info("Начало загрузки url: %s", url)
            async with self._session.get(url) as resp:
                resp.raise_for_status()
                result = await resp.text()
                logger.info("Завершение загрузки url: %s", url)
                return result

        except aiohttp.ClientResponseError as exc:
            logger.error("HTTP %s для %s", exc.status, url)

        except asyncio.TimeoutError:
            logger.error("Таймаут при запросе %s", url)

        except aiohttp.ClientError as exc:
            logger.error("Сетевая ошибка для %s: %s", url, exc)

        return None

    async def fetch_and_parse(self, url: str) -> dict:
        html = await self.fetch_url(url)
        parser = HTMLParser()
        return await parser.parse_html(html, url)

    async def close(self):
        if self._session is not None and not self._session.closed:
            await self._session.close()

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
