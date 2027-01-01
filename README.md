# 🤖🐲 Volt & Fauchi – Interactive TikTok LIVE Bot

Two 3D characters that react to questions and gifts on your TikTok LIVE: **Volt**, the DJ robot, and **Fauchi**, the little dragon.

> **This project was created entirely with AI.**

## 💬 Requests and Changes

I’m very open to ideas! **Feel free to ask** if you’d like something changed, such as new characters, gifts or features. Just open an [issue](../../issues). Bug reports are welcome too.

## ✨ Features

- Reads comments, gifts, likes, new followers and LIVE shares
- `!volt question` or `!fauchi question`: the character answers using AI and text-to-speech
- 🌹 Rose or Rosa: your next question gets priority
- 🍩 Doughnut: both characters dance to music
- 🎉 Big gifts (500 coins and up by default): both go completely wild
- The characters take turns and never talk over each other
- Browser control panel with settings, test buttons and event feed

> **Note:** The interface, voices and default replies are in German.

## 🚀 Installation (Windows)

1. Install [Python 3.12](https://www.python.org/downloads/) (including the “py launcher”).
2. Install [Ollama](https://ollama.com) (for the AI).
3. Download the project (“Code” → “Download ZIP”) and extract it completely.
4. Double-click `start.bat`. On first launch it downloads the AI model (about 2 GB).

## 🎬 Usage

1. In the control panel (http://127.0.0.1:8765), click **“Bühne öffnen”** (open stage), then **“Ton aktivieren”** (enable sound).
2. Try it out with the test buttons.
3. Start your LIVE in TikTok LIVE Studio, enter your TikTok username and click **“Verbinden”** (connect).
4. Add the stage window as a window source and enable desktop audio capture.

## 🛠️ Built With

Python, aiohttp, [TikTokLive](https://github.com/isaackogan/TikTokLive), Ollama, edge-tts and three.js.

## ⚠️ Important Notes

- This is **not an official TikTok product**.
- TikTokLive (including its third-party signing service) and edge-tts are unofficial and may stop working at any time.
- Don’t leave your stream unattended, label AI replies and follow TikTok’s guidelines.
- The word blocklist is only a basic filter and no substitute for moderation.
- Use at your own risk.
