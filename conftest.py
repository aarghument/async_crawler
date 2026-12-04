import asyncio

import pytest_asyncio
from aiohttp import web


@pytest_asyncio.fixture
async def server(aiohttp_server):

    async def success_handler(request):
        return web.Response(text="Hello, world!")

    async def delay_handler(request):
        await asyncio.sleep(0.5)
        return web.Response(text="Delayed response")

    async def error_handler(request):
        status = int(request.match_info["status"])
        return web.Response(status=status)

    app = web.Application()

    app.router.add_get("/success", success_handler)
    app.router.add_get("/delay", delay_handler)
    app.router.add_get("/error/{status}", error_handler)

    return await aiohttp_server(app)
