import pyautogui
import time
import pytesseract
import cv2
import numpy as np
from PIL import ImageGrab

# ⬇️ Update this with your actual info panel region coordinates
INFO_PANEL_CROP = (332, 1385, 489, 1523)  # (x1, y1, x2, y2)

# Cursor movement range across candles
START_X = 256
END_X = 1984
Y_FIXED = 728

MOVE_DURATION = 3         # seconds to move from START_X to END_X
CAPTURE_INTERVAL = 0.05   # 20 fps approx

# Optional: set path if tesseract not in PATH
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def smooth_move_and_capture():
    start_time = time.time()
    elapsed = 0
    unique_ohlc = set()

    def extract_ohlc_text():
        x1, y1, x2, y2 = INFO_PANEL_CROP
        img = ImageGrab.grab(bbox=(x1, y1, x2, y2))
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        text = pytesseract.image_to_string(img_cv)
        return text

    def parse_ohlc(text):
        lines = text.splitlines()
        data = []
        for line in lines:
            if ":" in line:
                key, val = line.split(":")
                key = key.strip().lower()
                try:
                    val = round(float(val.strip()), 3)
                    data.append(f"{key}:{val}")
                except:
                    continue
        if len(data) == 4:
            return tuple(data)  # hashable
        return None

    pyautogui.moveTo(START_X, Y_FIXED)
    while elapsed < MOVE_DURATION:
        fraction = elapsed / MOVE_DURATION
        x = int(START_X + (END_X - START_X) * fraction)
        pyautogui.moveTo(x, Y_FIXED)
        time.sleep(CAPTURE_INTERVAL)

        text = extract_ohlc_text()
        ohlc_tuple = parse_ohlc(text)
        if ohlc_tuple:
            unique_ohlc.add(ohlc_tuple)

        elapsed = time.time() - start_time

    pyautogui.moveTo(END_X, Y_FIXED)

    parsed_data = []
    for entry in unique_ohlc:
        d = {}
        for pair in entry:
            k, v = pair.split(":")
            d[k] = float(v)
        parsed_data.append(d)

    return parsed_data

if __name__ == "__main__":
    print("Starting in 5 seconds...")
    time.sleep(5)
    result = smooth_move_and_capture()
    for i, candle in enumerate(sorted(result, key=lambda x: x['open'])):
        print(f"Candle {i+1}: {candle}")
