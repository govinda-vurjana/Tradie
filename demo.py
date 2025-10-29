# indicators.py
import pandas as pd
import numpy as np
# import openai
from openai import OpenAI
import os
import json
from trading_config import TradingConfig


class IndicatorCalculator:
    def __init__(self, prices):
        self.prices = prices

    def calculate_sma(self, period):
        return pd.Series(self.prices).rolling(window=period).mean().tolist()

    def calculate_ema(self, period):
        return pd.Series(self.prices).ewm(span=period, adjust=False).mean().tolist()

    def calculate_momentum(self, period):
        momentum = np.diff(self.prices, n=period, prepend=self.prices[0])
        return [0] * (period - 1) + momentum.tolist()

    def calculate_rsi(self, period=14):
        price_series = pd.Series(self.prices)
        delta = price_series.diff()
        gain = delta.where(delta > 0, 0).rolling(window=period).mean()
        loss = -delta.where(delta < 0, 0).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.fillna(50).tolist()

    def calculate_macd(self, short_period=12, long_period=26, signal_period=9):
        short_ema = pd.Series(self.prices).ewm(span=short_period, adjust=False).mean()
        long_ema = pd.Series(self.prices).ewm(span=long_period, adjust=False).mean()
        macd = short_ema - long_ema
        signal_line = macd.ewm(span=signal_period, adjust=False).mean()
        return macd.tolist(), signal_line.tolist()

    def detect_double_top(self):
        p = self.prices
        if len(p) < 5:
            return 0
        return int(p[-1] < p[-3] and p[-2] > p[-4] and p[-3] > p[-5])

    def detect_double_bottom(self):
        p = self.prices
        if len(p) < 5:
            return 0
        return int(p[-1] > p[-3] and p[-2] < p[-4] and p[-3] < p[-5])


# predictor.py
# from indicators import IndicatorCalculator

class TrendPredictor:
    def __init__(self, ohlc_data):
        self.closes = [c['close'] for c in ohlc_data]
        self.calc = IndicatorCalculator(self.closes)
        self.weights = {
            "ema_crossover": 1.5,
            "macd_signal_crossover": 1.2,
            "momentum_positive": 1.0,
            "double_bottom": 1.8,
            "double_top": -1.8
        }

    def predict(self):
        if len(self.closes) < 21:
            return -1, 0, {}, self.weights

        ema_9 = self.calc.calculate_ema(9)
        ema_21 = self.calc.calculate_ema(21)
        macd, macd_signal = self.calc.calculate_macd()
        momentum = self.calc.calculate_momentum(3)
        rsi = self.calc.calculate_rsi(7)
        double_top = self.calc.detect_double_top()
        double_bottom = self.calc.detect_double_bottom()

        ema_crossover = int(ema_9[-1] > ema_21[-1]) * self.weights["ema_crossover"]
        macd_signal_crossover = int(macd[-1] > macd_signal[-1]) * self.weights["macd_signal_crossover"]
        momentum_positive = int(momentum[-1] > 0) * self.weights["momentum_positive"]
        double_bottom_score = double_bottom * self.weights["double_bottom"]
        double_top_score = double_top * self.weights["double_top"]

        trend_score = sum([
            ema_crossover,
            macd_signal_crossover,
            momentum_positive,
            double_bottom_score,
            double_top_score
        ])

        max_score = sum(abs(v) for v in self.weights.values())
        probability = (trend_score / max_score) * 100

        trend = 1 if probability >= 70 else 0 if probability <= 30 else -1
        trend_label = "Uptrend" if trend == 1 else "Downtrend" if trend == 0 else "Uncertain"

        return trend, probability, {
            "ema_9": ema_9[-1],
            "ema_21": ema_21[-1],
            "macd": macd[-1],
            "macd_signal": macd_signal[-1],
            "momentum": momentum[-1],
            "rsi": rsi[-1],
            "double_top": double_top,
            "double_bottom": double_bottom,
            "trend_score": trend_score,
            "trend_decision": trend_label,
            "trend_probability": f"{probability:.2f}%"
        }, self.weights


# analyzer.py
import threading
import time
import csv
from datetime import datetime
import cv2
import numpy as np
import pandas as pd
import pytesseract
from PIL import ImageGrab
import pyautogui
import keyboard
# from predictor import TrendPredictor

class TradingAnalyzer:
    def __init__(self, crop_area=None, capture_interval=0.01):
        self.crop_area = crop_area if crop_area else TradingConfig.get_ohlc_capture_coords()
        self.capture_interval = capture_interval
        self.ohlc_data = []
        self._seen_keys = set()
        self.stop_flag = threading.Event()
        pytesseract.pytesseract.tesseract_cmd = TradingConfig.FILE_PATHS['tesseract_path']

    def grab_text(self):
        x1, y1, x2, y2 = self.crop_area
        img = ImageGrab.grab(bbox=(x1, y1, x2, y2))
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        return pytesseract.image_to_string(img_cv)
    
    def generate_prompt_and_send_to_gpt(self, indicators: dict, ohlc_data: list):
        prompt = (
            "Consider the given data aloso indentify false moves or outliers , if any and calculate, analyse resistances, supports, other metrics indictors using TA-lib library etc if necessary calculate and give me the analyse report:\n\n"
            f"OHLC Series (most recent last):\n{ohlc_data}\n\n"  # Use only last 10 for brevity
            # f"Technical Indicators:\n"
            # f" - EMA 9: {indicators['ema_9']:.4f}\n\n"
            # f" - EMA 21: {indicators['ema_21']:.4f}\n"
            # f" - MACD: {indicators['macd']:.4f}\n"
            # f" - MACD Signal: {indicators['macd_signal']:.4f}\n"
            # f" - RSI: {indicators['rsi']:.2f}\n"
            # f" - Momentum: {indicators['momentum']:.4f}\n"
            # f" - Double Top Detected: {'Yes' if indicators['double_top'] else 'No'}\n"
            # f" - Double Bottom Detected: {'Yes' if indicators['double_bottom'] else 'No'}\n\n"
            "Based on this, please respond with ONLY JSON format like:\n"
            "{\n"
            "  \"explanation\": \"...\",\n"
            "  \"chance\": \"...%\",\n"
            "  \"signal\": \"BUY\" | \"SELL\" | \"UNCERTAIN\",\n"
            "  \"duration\": \"30s\" | \"1m\" | \"2m\" | etc\n"
            "}\n"
        )

        client = OpenAI(api_key=TradingConfig.API_KEYS['openai'])
        response = client.chat.completions.create(
            model="gpt-4o",
            temperature=0,
            max_tokens=400,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a trading strategy analyst. "
                        "Only return pure JSON (no markdown) as output for further automation. "
                        "Base your signal strictly on the indicators and OHLC data provided."
                    )
                },
                {"role": "user", "content": prompt}
            ]
        )

        raw = response.choices[0].message.content.strip()

        # Clean formatting
        if raw.startswith("```"):
            lines = raw.splitlines()
            raw = "\n".join(line for line in lines if not line.strip().startswith("```")).strip()

        try:
            result = json.loads(raw)
        except json.JSONDecodeError:
            print("❌ Could not parse model JSON. Raw:\n", raw)
            return {"explanation": "parse_error", "chance": "0%", "signal": "UNCERTAIN", "duration": "UNKNOWN"}

        # Normalize
        conf = int(''.join(filter(str.isdigit, result.get("chance", "0"))))
        sig = result.get("signal", "").upper()
        dur = result.get("duration", "UNKNOWN").lower()

        if sig not in ["BUY", "SELL"] or conf < 70:
            sig = "UNCERTAIN"

        result["chance"] = f"{conf}%"
        result["signal"] = sig
        result["duration"] = dur
        return result

    def parse_ohlc(self, text):
        lines = text.splitlines()
        out = {}
        for line in lines:
            if ":" in line:
                try:
                    k, v = line.split(":", 1)
                    k = k.strip().lower()
                    v = round(float(v.strip()), 6)
                    if k in {"open", "high", "low", "close"}:
                        out[k] = v
                except:
                    continue
        return out if len(out) == 4 else None

    def monitor_ohlc(self):
        print("\U0001f7e2 Monitoring... Press 'q' to stop.\n")
        while not self.stop_flag.is_set():
            text = self.grab_text()
            parsed = self.parse_ohlc(text)
            if parsed:
                key = tuple(sorted(parsed.items()))
                if key not in self._seen_keys:
                    self._seen_keys.add(key)
                    self.ohlc_data.append(parsed)
                    # print(f"Captured: {parsed}")
            time.sleep(self.capture_interval)

    def smooth_cursor_move(self, start_x, end_x, y, speed_pixels_per_sec=500):
        distance = abs(end_x - start_x)
        duration = distance / speed_pixels_per_sec
        steps = max(int(speed_pixels_per_sec / 2), 30)
        interval = duration / steps
        x_positions = np.linspace(start_x, end_x, steps)
        for x in x_positions:
            pyautogui.moveTo(int(x), y)
            time.sleep(interval)



    def save_snapshot(self,true_trend):
        from rag_agent import RagAgent
        trend, prob, indicators, _ = TrendPredictor(self.ohlc_data).predict()
        gpt_result = self.generate_prompt_and_send_to_gpt(indicators, self.ohlc_data)

        # 👇 Combine latest OHLC + indicators into a flat dict
        last_candle = self.ohlc_data[-1]  # should be a dict
        new_row_data = {**indicators}

        # 🧠 Run RAG Agent
        rag = RagAgent()
        similar_cases, distances, predicted_trend = rag.query(new_row_data)

        print("\n🔍 Top Similar Cases:")
        print(similar_cases[['true_trend']])
        print("\n🧠 RAG Predicted Trend:", predicted_trend)
        print("📏 Distances (lower = more similar):", distances)

        print("\n🤖 GPT Signal Result")
        print("────────────────────────────")
        print("Explanation :", gpt_result["explanation"])
        print("Chance      :", gpt_result["chance"])
        print("SIGNAL      :", gpt_result["signal"])
        print("Duration    :", gpt_result["duration"])
        print("────────────────────────────")
        print(f"\n📊 Predicted Trend: {indicators['trend_decision']}, Probability: {indicators['trend_probability']}")

        # true_trend = input("📥 Enter the TRUE trend (uptrend/downtrend): ").strip().capitalize()

        snapshot = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_candles": len(self.ohlc_data),
            **last_candle,
            **indicators,
            # GPT output
            "gpt_signal": gpt_result.get("signal"),
            "gpt_chance": gpt_result.get("chance"),
            "gpt_duration": gpt_result.get("duration"),
            "gpt_explanation": gpt_result.get("explanation"),
            # RAG prediction info
            "rag_prediction": predicted_trend,
            "rag_similarity_1": distances,
            "rag_top_match_trend": similar_cases[['true_trend']],
            # OHLC history and true label
            "ohlc_series": str(self.ohlc_data),
            "true_trend": true_trend
        }

        # Save or append to snapshot CSV
        try:
            df_existing = pd.read_csv("nNew_trade_snapshots.csv")
            df_updated = pd.concat([df_existing, pd.DataFrame([snapshot])], ignore_index=True)
        except FileNotFoundError:
            df_updated = pd.DataFrame([snapshot])

        df_updated.to_csv("nNew_trade_snapshots.csv", index=False)
        print("✅ Snapshot saved to nNew_trade_snapshots.csv")

        # Save raw OHLC data for backup
        with open("nnew_ohlc_dump.csv", "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["open", "high", "low", "close"])
            writer.writeheader()
            writer.writerows(self.ohlc_data)
        print("✔️ Raw OHLC data saved to nnew_ohlc_dump.csv")



    # def save_snapshot(self):
    #     trend, prob, indicators, _ = TrendPredictor(self.ohlc_data).predict()

    #     gpt_result = self.generate_prompt_and_send_to_gpt(indicators, self.ohlc_data)

    #     print("\n🤖 GPT Signal Result")
    #     print("────────────────────────────")
    #     print("Explanation :", gpt_result["explanation"])
    #     print("Chance      :", gpt_result["chance"])
    #     print("SIGNAL      :", gpt_result["signal"])
    #     print("Duration    :", gpt_result["duration"])
    #     print("────────────────────────────")
    #     print(f"\n📊 Predicted Trend: {indicators['trend_decision']}, Probability: {indicators['trend_probability']}")

    #     true_trend = input("📥 Enter the TRUE trend (uptrend/downtrend): ").strip().capitalize()

    #     snapshot = {
    #         "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    #         "total_candles": len(self.ohlc_data),
    #         **self.ohlc_data[-1],  # last OHLC candle
    #         **indicators,  # trend_decision, trend_probability, etc.
    #         # 🧠 GPT response
    #         "gpt_signal": gpt_result.get("signal"),
    #         "gpt_chance": gpt_result.get("chance"),
    #         "gpt_duration": gpt_result.get("duration"),
    #         "gpt_explanation": gpt_result.get("explanation"),
    #         # 📈 Full OHLC data as string
    #         "ohlc_series": str(self.ohlc_data),
    #         # ✅ User-labeled actual result
    #         "true_trend": true_trend
    #     }

    #     # Save or append to snapshot CSV
    #     try:
    #         df_existing = pd.read_csv("New_trade_snapshots.csv")
    #         df_updated = pd.concat([df_existing, pd.DataFrame([snapshot])], ignore_index=True)
    #     except FileNotFoundError:
    #         df_updated = pd.DataFrame([snapshot])

    #     df_updated.to_csv("New_trade_snapshots.csv", index=False)
    #     print("✅ Snapshot saved to New_trade_snapshots.csv")

    #     # Save raw OHLC data for backup
    #     with open("new_ohlc_dump.csv", "w", newline="") as f:
    #         writer = csv.DictWriter(f, fieldnames=["open", "high", "low", "close"])
    #         writer.writeheader()
    #         writer.writerows(self.ohlc_data)
    #     print("✔️ Raw OHLC data saved to new_ohlc_dump.csv")

    def run(self):
        print("\u26a0\ufe0f Focus your chart window. Starting in 5 seconds...")
        time.sleep(5)

        # Start monitoring thread
        thread = threading.Thread(target=self.monitor_ohlc)
        thread.start()

        # Start cursor movement in another thread so main thread can wait
        move_thread = threading.Thread(
            target=self.smooth_cursor_move,
            args=(256, 1980, 728),
            kwargs={'speed_pixels_per_sec': 1200}
        )
        move_thread.start()

        # Wait until cursor reaches or passes end_x
        while True:
            x, _ = pyautogui.position()
            if x >= 1980:
                break
            time.sleep(0.01)  # check every 10ms

        # Continue after cursor reached destination
        self.stop_flag.set()
        thread.join()

        print(f"\n\U0001f6d1 Stopped. Total unique candles captured: {len(self.ohlc_data)}")
        # for i, c in enumerate(self.ohlc_data, 1):
            # print(f"{i:>3}: {c}")
        return self.ohlc_data
        # self.save_snapshot()


    # def run(self):
    #     print("\u26a0\ufe0f Focus your chart window. Starting in 5 seconds...")
    #     time.sleep(5)
    #     thread = threading.Thread(target=self.monitor_ohlc)
    #     thread.start()
    #     self.smooth_cursor_move(start_x=256, end_x=1984, y=728, speed_pixels_per_sec=1200)
    #     keyboard.wait('q')
    #     self.stop_flag.set()
    #     thread.join()
    #     print(f"\n\U0001f6d1 Stopped. Total unique candles captured: {len(self.ohlc_data)}")
    #     for i, c in enumerate(self.ohlc_data, 1):
    #         print(f"{i:>3}: {c}")
    #     self.save_snapshot()

# if __name__ == "__main__":
#     analyzer = TradingAnalyzer()
#     analyzer.run()
