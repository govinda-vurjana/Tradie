"""
chart_signal.py
~~~~~~~~~~~~~~~
Capture your trading chart every 10 minutes, send it to GPT‑4o for
signal extraction, and print only the result: BUY, SELL, or WAIT.

IMPORTANT
---------
* Set OPENAI_API_KEY in your environment or .env file.
* Adjust TOP_LEFT / BOTTOM_RIGHT to your chart window size.
* No analysis is printed – only the final signal.

Dependencies
------------
pip install openai pyautogui opencv-python python-dotenv
"""

from __future__ import annotations

import base64
import json
import os
import time
from datetime import datetime, timezone
from mimetypes import guess_type

import pyautogui
from openai import OpenAI
from trading_config import TradingConfig

# ---------------------------------------------------------------------
# 1)  Config & setup
# ---------------------------------------------------------------------
API_KEY = TradingConfig.API_KEYS['openai']
if not API_KEY:
    raise RuntimeError("OPENAI_API_KEY not found – export it or add to .env")

client = OpenAI(api_key=API_KEY)

SAVE_ROOT = "dataset"
SCREENSHOT_DIR = os.path.join(SAVE_ROOT, "screenshots")
LOG_FILE = os.path.join(SAVE_ROOT, "signal_log.txt")

TOP_LEFT: tuple[int, int] = (71, 86)
BOTTOM_RIGHT: tuple[int, int] = (2428, 1593)
WIDTH, HEIGHT = BOTTOM_RIGHT[0] - TOP_LEFT[0], BOTTOM_RIGHT[1] - TOP_LEFT[1]

os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(SAVE_ROOT, exist_ok=True)

# ---------------------------------------------------------------------
# 2)  Helper functions
# ---------------------------------------------------------------------

def utc_now_str() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def data_url_from_local_image(path: str) -> str:
    mime_type, _ = guess_type(path)
    if mime_type is None:
        mime_type = "application/octet-stream"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime_type};base64,{b64}"


def capture_chart() -> str:
    fname = f"{datetime.utcnow():%Y%m%dT%H%M%SZ}.png"
    fpath = os.path.join(SCREENSHOT_DIR, fname)
    img = pyautogui.screenshot(region=(TOP_LEFT[0], TOP_LEFT[1], WIDTH, HEIGHT))
    img.save(fpath)
    return fpath


def get_signal(image_path: str) -> str:
    prompt = (
        "Look only at the supplied chart image analyse and do all the research and respond with one word: BUY, SELL, or WAIT."
    )

    data_url = data_url_from_local_image(image_path)

    messages = [
        {"role": "system", "content": "You are a trading assistant."},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": data_url, "detail": "high"}},
            ],
        },
    ]

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        temperature=0,
        max_tokens=3,
    )

    return response.choices[0].message.content.strip().upper()


def log_signal(signal: str):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps({"timestamp_utc": utc_now_str(), "signal": signal}) + "\n")


# ---------------------------------------------------------------------
# 3)  Main loop – capture every 10 minutes
# ---------------------------------------------------------------------

INTERVAL_MIN = 10
print("🟢  Signal loop running. Press Ctrl‑C to stop.")
try:
    while True:
        screenshot_path = capture_chart()
        signal = get_signal(screenshot_path)
        print(signal)
        log_signal(signal)
        time.sleep(INTERVAL_MIN * 60)
except KeyboardInterrupt:
    print("\n👋  Stopped by user.")
