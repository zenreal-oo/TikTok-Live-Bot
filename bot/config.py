"""Einstellungen laden und speichern (config.json)."""
import json
from pathlib import Path

PATH = Path(__file__).parent.parent / "config.json"
DEFAULTS = {
    "username": "", "sign_api_key": "",
    "ai_enabled": True, "cooldown": 25,
    "ai_url": "http://127.0.0.1:11434/v1/chat/completions",
    "ai_model": "llama3.2", "ai_key": "",
    "persona": "Du bist Volt, ein cooler, witziger DJ-Roboter im Livestream. "
               "Antworte auf Deutsch, jugendfrei, in maximal 2 kurzen Sätzen.",
    "voice": "de-DE-ConradNeural", "voice2": "de-DE-KatjaNeural",
    "persona2": "Du bist Fauchi, ein frecher, fröhlicher kleiner Drache im Livestream. "
                "Antworte auf Deutsch, jugendfrei, in maximal 2 kurzen Sätzen.", "blocklist": "", "like_step": 100,
    "priority_gifts": "Rose, Rosa", "only_priority": False, "big_coins": 500,
    "actions": {
        "follow": {"anim": "wave", "say": "Danke fürs Folgen, {user}!"},
        "share": {"anim": "jump", "say": "Danke fürs Teilen, {user}!"},
        "likes": {"anim": "love", "say": "Wow, {count} Likes!"},
        "gift": {"anim": "jump", "say": "Danke für {count} mal {gift}, {user}!"},
        "gift:Rose": {"anim": "love", "say": "Eine Rose von {user}! Stell mir jetzt deine Frage."},
        "gift:Rosa": {"anim": "love", "say": "Eine Rosa von {user}! Stell mir jetzt deine Frage."},
        "gift:TikTok": {"anim": "jump", "say": "Danke {user}!"},
        "gift:GG": {"anim": "jump", "say": "GG, {user}!"},
        "gift:Ice Cream Cone": {"anim": "love", "say": "Lecker, ein Eis! Danke {user}!"},
        "gift:Finger Heart": {"anim": "love", "say": "Ich hab dich auch lieb, {user}!"},
        "gift:Perfume": {"anim": "love", "say": "Mmh, ich dufte! Danke {user}!"},
        "gift:Doughnut": {"anim": "dance", "say": "Ein Donut! Party für {user}!"},
        "gift:Paper Crane": {"anim": "wave", "say": "So ein schöner Kranich, {user}!"},
        "gift:Cap": {"anim": "jump", "say": "Coole Kappe, {user}!"},
        "gift:Hat and Mustache": {"anim": "jump", "say": "Wie sehe ich aus, {user}?"},
        "gift:Confetti": {"anim": "dance", "say": "Konfetti! Danke {user}!"},
        "gift:Swan": {"anim": "love", "say": "Ein Schwan! Danke {user}!"},
        "gift:Money Gun": {"anim": "crazy", "say": "Geldregen! {user}, du bist verrückt!"},
        "gift:Galaxy": {"anim": "crazy", "say": "Eine Galaxie! Ich flippe aus! Danke {user}!"},
        "gift:Fireworks": {"anim": "crazy", "say": "Feuerwerk! {user}, du bist der Hammer!"},
        "gift:Interstellar": {"anim": "crazy", "say": "Ich fliege ins All! Danke {user}!"},
        "gift:Lion": {"anim": "crazy", "say": "Ein Löwe! Ich kann nicht mehr, {user}!"},
        "gift:TikTok Universe": {"anim": "crazy", "say": "Das ganze Universum! Unfassbar, {user}!"},
    },
}

def load() -> dict:
    saved = json.loads(PATH.read_text("utf-8")) if PATH.exists() else {}
    saved["actions"] = {**DEFAULTS["actions"], **saved.get("actions", {})}
    return {**DEFAULTS, **saved}

def save(cfg: dict) -> None:
    PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), "utf-8")
