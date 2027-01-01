"""Verteilt Events an Aktionen, KI, Sprache und offene Browserseiten."""
import asyncio
import time
from TikTokLive import TikTokLiveClient
from TikTokLive.client.web.web_settings import WebDefaults
from TikTokLive.events import (CommentEvent, ConnectEvent, DisconnectEvent,
                               FollowEvent, GiftEvent, LikeEvent, ShareEvent)
from . import config, services

class Bot:
    def __init__(self):
        self.cfg = config.load()
        self.sockets = set()
        self.queue = asyncio.PriorityQueue()  # kleinste Zahl kommt zuerst
        self.seq = 0
        self.turn = 0      # wer als Nächstes dran ist
        self.vip = {}      # Nutzer-ID -> Zeitpunkt des Vorrang-Geschenks
        self.pending = {}  # Nutzer-ID -> letzte unbeantwortete Frage
        self.task = None
        self.likes = 0
        self.last_ai = 0.0

    async def send(self, **msg):
        for ws in list(self.sockets):
            try:
                await ws.send_json(msg)
            except Exception:
                self.sockets.discard(ws)

    async def log(self, text):
        await self.send(type="log", text=text)

    def clean(self, text):
        words = [w.strip().lower() for w in self.cfg["blocklist"].split(",") if w.strip()]
        return not any(w in text.lower() for w in words)

    def enqueue(self, prio, job):
        # Unwichtiges verfällt bei vollem Chat, Wichtiges (0 und 1) nie
        if prio < 2 or self.queue.qsize() < (15 if prio == 2 else 3):
            self.seq += 1
            self.queue.put_nowait((prio, self.seq, job))

    def next_turn(self):
        self.turn = 1 - self.turn
        return self.turn

    async def handle(self, kind, user="", text="", gift="", count=1, uid="", coins=0):
        if not self.clean(user):
            user = "jemand"
        await self.log(f"{kind}: {user} {text or gift} {count if count > 1 else ''}")
        if kind == "comment":
            first, _, rest = text.strip().partition(" ")
            command = first.lower()
            is_question = command in ("!volt", "!fauchi", "!ki")
            who = {"!volt": 0, "!fauchi": 1}.get(command)
            if who is None:
                who = self.next_turn()
            question = (who, rest.strip() if is_question else text)
            if not self.cfg["ai_enabled"] or not self.clean(text):
                return
            if time.time() - self.vip.get(uid, 0) < 180:
                del self.vip[uid]
                self.enqueue(1, ("ai", user, question))
            elif is_question:
                self.pending[uid] = (time.time(), question)
                ready = uid == "test" or time.time() - self.last_ai >= float(self.cfg["cooldown"])
                if ready and not self.cfg["only_priority"] and self.queue.qsize() < 2:
                    self.last_ai = time.time()
                    del self.pending[uid]
                    self.enqueue(3, ("ai", user, question))
            return
        prio = 3
        if kind == "gift":
            prio = 0 if coins * count >= int(self.cfg["big_coins"]) else 2
            names = [n.strip().lower() for n in self.cfg["priority_gifts"].split(",")]
            if gift.lower() in names and self.cfg["ai_enabled"]:
                asked, question = self.pending.pop(uid, (0, ""))
                if time.time() - asked < 60:  # kurz vorher gefragt
                    self.enqueue(1, ("ai", user, question))
                else:
                    self.vip[uid] = time.time()
        if kind == "likes":
            step = max(1, int(self.cfg["like_step"]))
            before, self.likes = self.likes, self.likes + count
            if before // step == self.likes // step:
                return
            count = self.likes // step * step
        actions = self.cfg["actions"]
        name = "doughnut" if gift.lower() == "donut" else gift.lower()
        lower = {k.lower(): v for k, v in actions.items()}
        action = lower.get(f"gift:{name}") if kind == "gift" else None
        action = action or actions.get(kind)
        if action:
            anim = "crazy" if prio == 0 else action.get("anim", "jump")
            say = (action.get("say", "").replace("{user}", user)
                   .replace("{gift}", gift).replace("{count}", str(count)))
            self.enqueue(prio, ("say", anim, say))

    async def worker(self):
        while True:
            prio, _, (kind, a, b) = await self.queue.get()
            try:
                if kind == "ai":
                    who, question = b
                    persona = self.cfg["persona2" if who else "persona"]
                    anim, text = "talk", await services.ask_ai(self.cfg, persona, a, question)
                    if not self.clean(text):
                        continue
                    await self.log(f"{('Volt', 'Fauchi')[who]} an {a}: {text}")
                else:
                    anim, text, who = a, b, self.next_turn()
                audio = None
                if text:
                    try:
                        audio = await services.speak(self.cfg, text, who)
                    except Exception as e:
                        await self.log(f"Sprachausgabe fehlgeschlagen: {e}")
                await self.send(type="react", anim=anim, text=text, audio=audio, prio=prio, who=who)
            except Exception as e:
                await self.log(f"Fehler (läuft die KI?): {e!r}")

    def make_client(self):
        WebDefaults.tiktok_sign_api_key = self.cfg["sign_api_key"] or None
        client = TikTokLiveClient(unique_id="@" + self.cfg["username"].strip().lstrip("@"))

        @client.on(ConnectEvent)
        async def connected(_):
            await self.log("Verbunden mit dem LIVE")

        @client.on(DisconnectEvent)
        async def disconnected(_):
            await self.log("Verbindung getrennt")

        @client.on(CommentEvent)
        async def comment(e):
            await self.handle("comment", e.user.nickname, text=e.comment, uid=str(e.user.id))

        @client.on(GiftEvent)
        async def gift(e):
            if not e.streaking:  # Kombos erst am Ende zählen
                await self.handle("gift", e.user.nickname, gift=e.gift.name,
                                  count=e.repeat_count,
                                  uid=str(e.user.id), coins=e.gift.diamond_count)

        @client.on(LikeEvent)
        async def like(e):
            await self.handle("likes", e.user.nickname, count=e.count)

        @client.on(FollowEvent)
        async def follow(e):
            await self.handle("follow", e.user.nickname)

        @client.on(ShareEvent)
        async def share(e):
            await self.handle("share", e.user.nickname)
        return client

    async def run(self):
        while True:
            client = self.make_client()
            try:
                # connect() wartet, bis die Verbindung endet
                await client.connect()
            except asyncio.CancelledError:
                if client.connected:
                    await client.disconnect()
                raise
            except Exception as e:
                await self.log(f"Keine Verbindung: {type(e).__name__}: {e}")
            await self.log("Neuer Versuch in 30 Sekunden")
            await asyncio.sleep(30)

    def stop(self):
        if self.task:
            self.task.cancel()
            self.task = None

    def start(self):
        self.stop()
        self.likes = 0
        if self.cfg["username"].strip():
            self.task = asyncio.create_task(self.run())
