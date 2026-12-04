import asyncio
from time import perf_counter

from async_crawler import AsyncCrawler


async def main():
    urls =  [
        "https://example.com",
        "https://www.python.org",
        "https://www.wikipedia.org",
        "https://github.com",
        "https://www.iana.org",
        "https://httpbin.org/status/200",
        "https://habr.com/ru/feed"
    ]

    try:
        start = perf_counter()
        async with AsyncCrawler(max_concurrent=10) as crawler:
            for url in urls:
                await crawler.fetch_url(url)

        sequential_time = perf_counter() - start

        start = perf_counter()

        async with AsyncCrawler(max_concurrent=10) as crawler:
            concurrent_results = await crawler.fetch_urls(urls)

        concurrent_time = perf_counter() - start

        print("\nРезультаты:")

        for url, content in concurrent_results.items():
            status = "SUCCESS" if content else "FAILED"
            print(f"{status:8} | {url} |")

        print(f"Последовательная загрузка: {sequential_time:.2f}s")
        print(f"Параллельная загрузка: {concurrent_time:.2f}s")
        print(
            f"Ускорение: "
            f"{sequential_time / concurrent_time:.2f}x"
        )
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    asyncio.run(main())
