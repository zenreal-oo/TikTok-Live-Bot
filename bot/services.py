"""KI-Antwort (OpenAI-kompatibel, z. B. Ollama) und Sprachausgabe (edge-tts)."""
import uuid
from pathlib import Path
import aiohttp
import edge_tts

AUDIO = Path(__file__).parent.parent / "audio"

async def ask_ai(cfg, persona, user, text):
    headers = {"Authorization": f"Bearer {cfg['ai_key']}"} if cfg["ai_key"] else {}
    body = {"model": cfg["ai_model"], "max_tokens": 120, "messages": [
        {"role": "system", "content": persona},
        {"role": "user", "content": f"Zuschauer {user} schreibt: {text[:300]}"}]}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=40)) as s:
        async with s.post(cfg["ai_url"], json=body, headers=headers) as r:
            r.raise_for_status()
            data = await r.json()
    return data["choices"][0]["message"]["content"].strip()

async def speak(cfg, text, who):
    """Erzeugt eine MP3 und gibt ihre URL zurück."""
    AUDIO.mkdir(exist_ok=True)
    for old in sorted(AUDIO.glob("*.mp3"), key=lambda p: p.stat().st_mtime)[:-20]:
        old.unlink(missing_ok=True)
    name = f"{uuid.uuid4().hex}.mp3"
    await edge_tts.Communicate(text, cfg["voice2" if who else "voice"],
                               pitch="+35Hz" if who else "-5Hz").save(str(AUDIO / name))
    return f"/audio/{name}"
