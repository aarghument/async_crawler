from time import perf_counter

import aiohttp
import pytest

from async_crawler import AsyncCrawler


class TestAsyncCrawler:

    async def test_fetch_url(self, server):
        url = str(server.make_url("/success"))
        async with AsyncCrawler(max_concurrent=10) as crawler:
            result = await crawler.fetch_url(url)
        assert result == "Hello, world!"

    async def test_fetch_urls(self, server):
        urls = [
            str(server.make_url("/success")),
            str(server.make_url("/delay")),
        ]
        async with AsyncCrawler(max_concurrent=10) as crawler:
            results = await crawler.fetch_urls(urls)

        assert len(results) == 2
        assert results[urls[0]] == "Hello, world!"
        assert results[urls[1]] == "Delayed response"

    @pytest.mark.parametrize("status", [400, 403, 404, 500, 503])
    async def test_http_error(self, server, status):
        url = str(server.make_url(f"/error/{status}"))
        async with AsyncCrawler(max_concurrent=10) as crawler:
            result = await crawler.fetch_url(url)

        assert result is None

    async def test_invalid_url(self):
        async with AsyncCrawler(max_concurrent=10) as crawler:
            result = await crawler.fetch_url("invalid-url")
        assert result is None

    async def test_timeout(self, server, monkeypatch):
        async with AsyncCrawler(max_concurrent=10) as crawler:
            monkeypatch.setattr(
                crawler._session,
                "_timeout",
                aiohttp.ClientTimeout(total=0.1),
            )
            url = str(server.make_url("/delay"))
            result = await crawler.fetch_url(url)

        assert result is None

    async def test_empty_urls(self):
        async with AsyncCrawler(max_concurrent=10) as crawler:
            assert await crawler.fetch_urls([]) == {}


    async def test_concurrent_performance(self, server):
        urls = [
            str(server.make_url(f"/delay?id={i}"))
            for i in range(5)
        ]

        start = perf_counter()
        async with AsyncCrawler(max_concurrent=10) as crawler:
            for url in urls:
                await crawler.fetch_url(url)

        sequential_time = perf_counter() - start

        start = perf_counter()
        async with AsyncCrawler(max_concurrent=10) as crawler:
            await crawler.fetch_urls(urls)

        concurrent_time = perf_counter() - start

        assert concurrent_time < sequential_time
