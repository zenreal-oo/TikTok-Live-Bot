"""Startpunkt: lokaler Webserver für Steuerung und Overlay."""
import asyncio
from pathlib import Path
from aiohttp import web
from bot import config, services
from bot.core import Bot

ROOT = Path(__file__).parent
HOSTS = {"127.0.0.1:8765", "localhost:8765"}

@web.middleware
async def local_only(request, handler):
    # Fremde Webseiten dürfen die App nicht fernsteuern
    origin = request.headers.get("Origin")
    if request.host not in HOSTS or (origin and origin.split("//")[-1] not in HOSTS):
        raise web.HTTPForbidden()
    return await handler(request)

def create_app():
    app = web.Application(middlewares=[local_only])
    routes = web.RouteTableDef()

    @routes.get("/")
    async def dashboard(_):
        return web.FileResponse(ROOT / "web/dashboard.html")

    @routes.get("/overlay")
    async def overlay(_):
        return web.FileResponse(ROOT / "web/overlay.html")

    @routes.get("/ws")
    async def socket(request):
        ws = web.WebSocketResponse(heartbeat=30)
        await ws.prepare(request)
        app["bot"].sockets.add(ws)
        async for _ in ws:
            pass
        app["bot"].sockets.discard(ws)
        return ws

    @routes.get("/api/config")
    async def get_config(_):
        return web.json_response(app["bot"].cfg)

    @routes.post("/api/{cmd}")
    async def command(request):
        bot, cmd = app["bot"], request.match_info["cmd"]
        data = await request.json()
        if cmd == "config":
            bot.cfg.update({k: v for k, v in data.items() if k in config.DEFAULTS})
            config.save(bot.cfg)
        elif cmd == "connect":
            bot.start()
        elif cmd == "stop":
            bot.stop()
        elif cmd == "test":
            await bot.handle(data["kind"], "Testuser", data.get("text", ""),
                             data.get("gift", ""), data.get("count", 1), "test", data.get("coins", 0))
        return web.json_response({"ok": True})

    async def background(app):
        app["bot"] = Bot()
        worker = asyncio.create_task(app["bot"].worker())
        yield
        app["bot"].stop()
        worker.cancel()

    services.AUDIO.mkdir(exist_ok=True)
    routes.static("/audio", services.AUDIO)
    app.add_routes(routes)
    app.cleanup_ctx.append(background)
    return app

if __name__ == "__main__":
    web.run_app(create_app(), host="127.0.0.1", port=8765)
