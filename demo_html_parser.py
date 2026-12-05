import asyncio
import json

from async_crawler import AsyncCrawler

import logging

logging.basicConfig(
    level=logging.WARNING,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logging.captureWarnings(True)


async def main():
    urls = [
        "https://example.com",
        "https://www.python.org",
        "https://www.wikipedia.org",
        "https://github.com",
        "https://www.iana.org",
        "https://httpbin.org/html",
        "https://habr.com/ru/feed",
    ]

    async with AsyncCrawler(max_concurrent=10) as crawler:
        results = await asyncio.gather(
            *(crawler.fetch_and_parse(url) for url in urls),
            return_exceptions=True,
        )

    for url, result in zip(urls, results):
        if isinstance(result, BaseException):
            print(f"FAILED | {url} | {result}")
            continue

        output = {
            "url": url,
            "title": result.get("title"),
            "text_length": len(result.get("text", "")),
            "links_count": len(result.get("links", [])),
            "links": result.get("links", []),
            "images_count": len(result.get("images", [])),
        }

        print(json.dumps(output, indent=4, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
