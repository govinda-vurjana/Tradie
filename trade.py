import os
import cv2
import numpy as np
import pyautogui
import datetime
import pandas as pd
import json
from matplotlib import pyplot as plt

# =============================
# CONFIG & PATHS
# =============================
data_dir = "dataset/data"
screenshot_dir = "dataset/screenshots"
os.makedirs(data_dir, exist_ok=True)
os.makedirs(screenshot_dir, exist_ok=True)

csv_file = os.path.join(data_dir, "trading_data.csv")

# =============================
# INDICATORS
# =============================
def moving_average(data, window):
    return np.convolve(data, np.ones(window)/window, mode="valid")

def relative_strength_index(prices, window=14):
    deltas = np.diff(prices)
    seed = deltas[:window+1]
    up = seed[seed >= 0].sum()/window
    down = -seed[seed < 0].sum()/window
    rs = up / down if down != 0 else 0
    rsi = np.zeros_like(prices)
    rsi[:window] = 100. - 100./(1.+rs)

    for i in range(window, len(prices)):
        delta = deltas[i-1]
        upval = max(delta, 0)
        downval = -min(delta, 0)
        up = (up*(window-1) + upval)/window
        down = (down*(window-1) + downval)/window
        rs = up/down if down != 0 else 0
        rsi[i] = 100. - 100./(1.+rs)
    return rsi

def bollinger_bands(prices, window=20, num_std=2):
    rolling_mean = pd.Series(prices).rolling(window).mean()
    rolling_std = pd.Series(prices).rolling(window).std()
    upper_band = rolling_mean + (rolling_std * num_std)
    lower_band = rolling_mean - (rolling_std * num_std)
    return upper_band.values, lower_band.values

def macd(prices, short_window=12, long_window=26, signal_window=9):
    short_ema = pd.Series(prices).ewm(span=short_window, adjust=False).mean()
    long_ema = pd.Series(prices).ewm(span=long_window, adjust=False).mean()
    macd_line = short_ema - long_ema
    signal_line = macd_line.ewm(span=signal_window, adjust=False).mean()
    return macd_line.values, signal_line.values

# =============================
# PATTERN DETECTION
# =============================
def detect_patterns(candles):
    patterns = []
    if len(candles) < 2:
        return patterns
    for i in range(1, len(candles)):
        open1, high1, low1, close1 = candles[i-1]
        open2, high2, low2, close2 = candles[i]

        # Bullish Engulfing
        if close1 < open1 and close2 > open2 and close2 > open1 and open2 < close1:
            patterns.append("Bullish Engulfing")

        # Bearish Engulfing
        if close1 > open1 and close2 < open2 and close2 < open1 and open2 > close1:
            patterns.append("Bearish Engulfing")

        # Doji
        if abs(close2 - open2) <= (high2 - low2) * 0.1:
            patterns.append("Doji")
    return patterns

# =============================
# TREND PREDICTION (RULE-BASED)
# =============================
def predict_trend(prices, candles):
    ma5 = moving_average(prices, 5)
    ma10 = moving_average(prices, 10)
    rsi = relative_strength_index(prices)
    upper_bb, lower_bb = bollinger_bands(prices)
    macd_line, macd_signal = macd(prices)
    patterns = detect_patterns(candles)

    prediction = "neutral"
    reason = []

    if ma5[-1] > ma10[-1]:
        prediction = "up"
        reason.append("MA crossover bullish")
    if ma5[-1] < ma10[-1]:
        prediction = "down"
        reason.append("MA crossover bearish")
    if rsi[-1] > 70:
        prediction = "down"
        reason.append("RSI overbought")
    if rsi[-1] < 30:
        prediction = "up"
        reason.append("RSI oversold")
    if prices[-1] > upper_bb[-1]:
        prediction = "down"
        reason.append("Above upper BB")
    if prices[-1] < lower_bb[-1]:
        prediction = "up"
        reason.append("Below lower BB")
    if macd_line[-1] > macd_signal[-1]:
        prediction = "up"
        reason.append("MACD bullish")
    if macd_line[-1] < macd_signal[-1]:
        prediction = "down"
        reason.append("MACD bearish")
    if "Bullish Engulfing" in patterns:
        prediction = "up"
        reason.append("Bullish Engulfing")
    if "Bearish Engulfing" in patterns:
        prediction = "down"
        reason.append("Bearish Engulfing")

    return prediction, reason, {
        "ma5": ma5[-1],
        "ma10": ma10[-1],
        "rsi": rsi[-1],
        "upper_bb": upper_bb[-1],
        "lower_bb": lower_bb[-1],
        "macd": macd_line[-1],
        "macd_signal": macd_signal[-1],
        "patterns": patterns
    }

# =============================
# IMAGE PROCESSING
# =============================
def extract_candlestick_data(img_path):
    # dummy extraction: replace with OCR / vision pipeline
    np.random.seed(42)
    candles = []
    prices = []
    for _ in range(50):
        open_p = np.random.randint(100, 200)
        close_p = open_p + np.random.randint(-10, 10)
        high_p = max(open_p, close_p) + np.random.randint(0, 5)
        low_p = min(open_p, close_p) - np.random.randint(0, 5)
        candles.append([open_p, high_p, low_p, close_p])
        prices.append(close_p)
    return np.array(prices), candles

# =============================
# PLOT (DEBUG)
# =============================
def plot_indicators(prices, metrics):
    plt.figure(figsize=(12,6))
    plt.plot(prices, label="Price")
    plt.axhline(metrics["ma5"], linestyle="--", label="MA5")
    plt.axhline(metrics["ma10"], linestyle="--", label="MA10")
    plt.axhline(metrics["rsi"], linestyle="--", label="RSI")
    plt.legend()
    plt.show()

# =============================
# DATA LOGGER
# =============================
def log_data(timestamp, prices, candles, prediction, reason, metrics, trade_action, trade_status, trade_reason, true_trend):
    date_str = timestamp.strftime("%Y-%m-%d")
    time_str = timestamp.strftime("%H:%M:%S")
    day_of_week = timestamp.strftime("%A")

    row = {
        "timestamp": timestamp.isoformat(),
        "date": date_str,
        "time": time_str,
        "day_of_week": day_of_week,
        "last_price": prices[-1],
        "candle_open": candles[-1][0],
        "candle_high": candles[-1][1],
        "candle_low": candles[-1][2],
        "candle_close": candles[-1][3],
        "ma5": metrics["ma5"],
        "ma10": metrics["ma10"],
        "rsi": metrics["rsi"],
        "upper_bb": metrics["upper_bb"],
        "lower_bb": metrics["lower_bb"],
        "macd": metrics["macd"],
        "macd_signal": metrics["macd_signal"],
        "pattern": ";".join(metrics["patterns"]),
        "predicted_trend": prediction,
        "trade_action": trade_action,
        "trade_status": trade_status,
        "trade_reason": ";".join(reason),
        "true_trend": true_trend
    }

    # append to CSV
    df = pd.DataFrame([row])
    if not os.path.exists(csv_file):
        df.to_csv(csv_file, index=False)
    else:
        df.to_csv(csv_file, mode="a", header=False, index=False)

    # save JSON snapshot
    json_path = os.path.join(data_dir, f"{date_str}_{time_str.replace(':','-')}.json")
    with open(json_path, "w") as f:
        json.dump(row, f, indent=4)

    print(f"Logged data to {csv_file} and {json_path}")

# =============================
# MAIN EXECUTION
# =============================
if __name__ == "__main__":
    timestamp = datetime.datetime.now()

    # capture screenshot
    screenshot_path = os.path.join(screenshot_dir, f"{timestamp.strftime('%H%M%S')}.png")
    screenshot = pyautogui.screenshot()
    screenshot.save(screenshot_path)

    # extract data
    prices, candles = extract_candlestick_data(screenshot_path)

    # predict
    prediction, reason, metrics = predict_trend(prices, candles)

    # dummy trade execution
    trade_action = prediction if prediction in ["up","down"] else "hold"
    trade_status = "success" if trade_action != "hold" else "skipped"
    trade_reason = ", ".join(reason)

    print(f"Prediction: {prediction}, Reason: {reason}")
    print(f"Trade Action: {trade_action}, Status: {trade_status}")

    # ask true trend
    true_trend = input("Enter true trend (up/down/neutral): ").strip().lower()

    # log
    log_data(timestamp, prices, candles, prediction, reason, metrics,
             trade_action, trade_status, trade_reason, true_trend)

    # optional plot
    # plot_indicators(prices, metrics)
