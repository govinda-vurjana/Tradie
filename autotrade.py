# set the amount first.
import pyautogui
import time
import pyautogui
import time

import pyperclip
import pyautogui
import time

def update_price(x, y, new_price, delay=3):
    """
    Updates the price in a browser field using copy-paste.

    Args:
        x (int): X coordinate of the input field.
        y (int): Y coordinate of the input field.
        new_price (str or float): Price value to paste.
        delay (float): Optional delay before starting.
    """
    
    pyautogui.click(x, y)                  # Focus the input field
    time.sleep(0.3)

    pyautogui.hotkey('ctrl', 'a')          # Select all existing text
    time.sleep(0.2)

    pyperclip.copy(str(new_price))         # Copy new price to clipboard
    pyautogui.hotkey('ctrl', 'v')          # Paste into field
    time.sleep(0.5)




#select the chart and drag it for scanning 

import random

def chart_selector(plusx=186, plusy=149, delay=0.5):
    """
    Clicks the '+' button to open chart options, waits, then selects a random chart.

    Args:
        plusx (int): X coordinate of the '+' button.
        plusy (int): Y coordinate of the '+' button.
        delay (float): Delay (in seconds) between actions.
    """
    charts = [[446, 553], [414, 643], [408, 727], [396, 806]]

    # Step 1: Click the '+' button
    pyautogui.click(plusx, plusy)
    time.sleep(delay)

    # Step 2: Randomly choose a chart and click
    chart_index = random.randint(0, 3)
    chart_x, chart_y = charts[chart_index]
    pyautogui.click(chart_x, chart_y)
    time.sleep(delay)

    print(f"Selected chart index: {chart_index}, coordinates: ({chart_x}, {chart_y})")

# chart dragger 
import pyautogui
import time
import pyautogui
import time
from PIL import ImageGrab, Image
import os
import datetime

def chart_dragger(x1=396, x2=1180, y=778, delay=0.3):
    """
    Double-clicks on a chart at (x1, y), then drags it horizontally to (x2, y).

    Args:
        x1 (int): Starting X coordinate.
        x2 (int): Ending X coordinate.
        y (int): Y coordinate (same for both start and end).
        delay (float): Delay before starting the drag.
    """
    pyautogui.moveTo(x1, y)
    pyautogui.doubleClick()
    time.sleep(delay)
    pyautogui.dragTo(x2, y, duration=0.7, button='left')

# trade monitor 
import pytesseract
import pyautogui
import cv2
import numpy as np
import time
from PIL import ImageGrab, ImageOps

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
import pytesseract
from PIL import ImageGrab, Image, ImageOps, ImageEnhance
import os
import numpy as np
import re
from datetime import datetime



def preprocess_gray(image: Image.Image) -> Image.Image:
    """Convert to grayscale and apply slight contrast boost."""
    return ImageOps.autocontrast(image.convert("L"))

def ocr_clean(image: Image.Image, whitelist="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ:/₹.+-, ") -> str:
    config = f'--psm 7 -c tessedit_char_whitelist="{whitelist}"'
    text = pytesseract.image_to_string(image, config=config).strip()
    return text
def clean_profit_loss(raw_text: str) -> str:
    """
    Cleans the profit/loss OCR output by fixing misread dots and symbols.
    Keeps only one decimal point and formats correctly.
    """
    # Remove ₹ or other currency symbols
    raw_text = re.sub(r'[₹$€,]', '', raw_text)

    # Extract all digits and at most one decimal point
    numbers = re.findall(r'\d+', raw_text)

    if len(numbers) == 0:
        return "N/A"

    if len(numbers) == 1:
        return f"{numbers[0]} ₹"

    # Join all parts except the last as whole number, last two as decimal
    if len(numbers[-1]) == 2:
        whole = "".join(numbers[:-1])
        decimal = numbers[-1]
    else:
        whole = "".join(numbers[:-1])
        decimal = numbers[-1][:2]

    final_number = f"{whole}.{decimal}"

    return f"{final_number} ₹"

def clean_invested_amount(raw_text: str) -> str:
    """
    Cleans the invested amount OCR output.
    Removes ₹ or noise and ensures correct formatting.
    """
    raw_text = re.sub(r'[₹$€,]', '', raw_text)  # Remove currency symbols
    raw_text = re.sub(r'[^\d]', '', raw_text)   # Remove non-digit garbage

    if not raw_text:
        return "N/A"

    # If the number has more than 5 digits and ends in 2 (common OCR ₹ issue), drop the last digit
    if len(raw_text) > 5 and raw_text.endswith('2'):
        raw_text = raw_text[:-1]

    return raw_text


def extract_trade_info_from_panel(panel_coords: tuple) -> dict:
    left, top, right, bottom = panel_coords
    img = pyautogui.screenshot(region=(left, top, right - left, bottom - top))

    # Save screenshot for logging
    os.makedirs("traderesult/images", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = f"traderesult/images/trade_panel_{timestamp}.png"
    img.save(path)
    print(f"[*] Saved panel image: {path}")

    w, h = img.size

    # Define smart ROIs
    currency_roi = (w * 0.28, h * 0.05, w * 0.60, h * 0.50)
    # invested_roi = (w * 0.28, h * 0.50, w * 0.60, h * 0.95)
    # invested_roi = (w * 0.24, h * 0.50, w * 0.61, h * 0.95)
    invested_roi = (w * 0.22, h * 0.50, w * 0.61, h * 0.95)


    duration_roi = (w * 0.65, h * 0.05, w * 0.99, h * 0.50)
    result_roi = (w * 0.61, h * 0.50, w * 0.99, h * 0.95)

    def get_text(roi, label, whitelist) -> str:
        crop = img.crop(roi)
        gray = preprocess_gray(crop)
        raw = ocr_clean(gray, whitelist)
        print(f"[{label}] Raw OCR: {raw!r}")
        return raw

    # Run OCRs
    currency_raw = get_text(currency_roi, "currency", "ABCDEFGHIJKLMNOPQRSTUVWXYZ/")
    duration_raw = get_text(duration_roi, "duration", "0123456789:")
    invested_raw = get_text(invested_roi, "invested", "0123456789₹")
    invested_amount = clean_invested_amount(invested_raw)

    result_raw = get_text(result_roi, "result", "0123456789₹.+-")

    # Parse clean values
    currency_match = re.search(r'[A-Z]{3}/[A-Z]{3}', currency_raw)
    currency_pair = currency_match.group(0) if currency_match else currency_raw

    duration_match = re.search(r'\d{2}:\d{2}:\d{2}', duration_raw) or re.search(r'\d{2}:\d{2}', duration_raw)
    duration = duration_match.group(0) if duration_match else duration_raw

    invest_match = re.search(r'\d+\s?₹', invested_raw)
    invested_amount = invest_match.group(0) if invest_match else invested_raw

    result_match = re.search(r'[\+\-]?\d+(?:\.\d{1,2})?\s?₹', result_raw)
    profit_loss = result_match.group(0) if result_match else result_raw
    profit_loss = clean_profit_loss(result_raw)


    print("\nExtracted Trade Information:")
    print(f"  Currency Pair:   {currency_pair}")
    print(f"  Invested Amount: {invested_amount}")
    print(f"  Time Duration:   {duration}")
    print(f"  Profit/Loss:     {profit_loss}")

    return {
        "currency_pair": currency_pair,
        "invested_amount": invested_amount,
        "time_duration": duration,
        "profit_loss": profit_loss,
        "image_path": path
    }


# Automated click function
def click_button(action):
    positions = {"down": (2336, 690), "up": (2336, 531)}
    if action in positions:
        pyautogui.click(*positions[action])
        print(f"✅ Clicked {action} button.")


# update_price(2310,422,128)
# time.sleep(5)
# chart_selector()
# time.sleep(3)
# chart_dragger()


# while True:





import pandas as pd
import numpy as np
# import openai
from openai import OpenAI
import os
import json
import csv
from datetime import datetime




# def save_snapshot(self, ohlc_data):
#     import time
#     import re
#     import csv
#     import random
#     import pandas as pd
#     from datetime import datetime
#     from demo import TrendPredictor, IndicatorCalculator
#     from rag_agent import RagAgent

#     true_trend = "uncertain"

#     # Predict trend using ML model
#     trend, prob, indicators, _ = TrendPredictor(ohlc_data).predict()
#     last_candle = ohlc_data[-1]
#     new_row_data = {**indicators}

#     # 🧠 RAG Prediction
#     rag = RagAgent()
#     similar_cases, distances, predicted_trend = rag.query(new_row_data)

#     # 📌 RAG-based decision
#     action = None
#     if predicted_trend.lower() == "downtrend":
#         action = "down"
#     elif predicted_trend.lower() == "uptrend":
#         action = "up"
#     else:
#         action = random.choice(["up", "down"])
#         print("⚠️ RAG predicted trend is uncertain. Randomly choosing:", action)

#     click_button(action)
#     gpt_result = self.generate_prompt_and_send_to_gpt(indicators, ohlc_data)
#     time.sleep(120)
#     # Generate GPT signal
    

#     print("\n🔍 Top Similar Cases:")
#     print(similar_cases[['true_trend']])
#     print("\n🧠 RAG Predicted Trend:", predicted_trend)
#     print("📏 Distances (lower = more similar):", distances)

#     print("\n🤖 GPT Signal Result")
#     print("────────────────────────────")
#     print("Explanation :", gpt_result["explanation"])
#     print("Chance      :", gpt_result["chance"])
#     print("SIGNAL      :", gpt_result["signal"])
#     print("Duration    :", gpt_result["duration"])
#     print("────────────────────────────")
#     print(f"\n📊 Predicted Trend: {indicators['trend_decision']}, Probability: {indicators['trend_probability']}")

    

#     # Extract info from panel
#     trade_panel_coordinates = (2181, 926, 2504, 1015) 
#     trade_info = extract_trade_info_from_panel(panel_coords=trade_panel_coordinates)

#     print("\nExtracted Trade Information:")
#     print(f"  Currency Pair:   {trade_info['currency_pair']}")
#     print(f"  Invested Amount: {trade_info['invested_amount']}")
#     print(f"  Time Duration:   {trade_info['time_duration']}")
#     print(f"  Profit/Loss:     {trade_info['profit_loss']}")

#     # Determine true result
#     try:
#         profit_clean = re.sub(r'[^\d\.\-]', '', trade_info['profit_loss'])
#         profit_float = float(profit_clean)

#         if profit_float == 0.0:
#             true_trend = "uptrend"
#         else:
#             true_trend = "downtrend"
#     except ValueError:
#         print("❌ Could not parse profit/loss as a number.")

#     # 📝 Snapshot log
#     snapshot = {
#         "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#         "total_candles": len(ohlc_data),
#         **last_candle,
#         **indicators,
#         # GPT
#         "gpt_signal": gpt_result.get("signal"),
#         "gpt_chance": gpt_result.get("chance"),
#         "gpt_duration": gpt_result.get("duration"),
#         "gpt_explanation": gpt_result.get("explanation"),
#         # RAG
#         "rag_prediction": predicted_trend,
#         "rag_similarity_1": distances,
#         "rag_top_match_trend": similar_cases[['true_trend']],
#         # OHLC + outcome
#         "ohlc_series": str(ohlc_data),
#         "true_trend": true_trend,
#         # Trade Info
#         "trade_currency_pair": trade_info.get("currency_pair"),
#         "trade_invested_amount": trade_info.get("invested_amount"),
#         "trade_time_duration": trade_info.get("time_duration"),
#         "trade_profit_loss": trade_info.get("profit_loss")
#     }

#     # Save to CSV
#     try:
#         df_existing = pd.read_csv("rag_snapshots.csv")
#         df_updated = pd.concat([df_existing, pd.DataFrame([snapshot])], ignore_index=True)
#     except FileNotFoundError:
#         df_updated = pd.DataFrame([snapshot])

#     df_updated.to_csv("rag_snapshots.csv", index=False)
#     print("✅ Snapshot saved to rag_snapshots.csv")

#     # Backup OHLC
#     with open("rag__ohlc_dump.csv", "w", newline="") as f:
#         writer = csv.DictWriter(f, fieldnames=["open", "high", "low", "close"])
#         writer.writeheader()
#         writer.writerows(ohlc_data)
#     print("✔️ Raw OHLC data saved to ohlc_dump.csv")

#     return true_trend


def save_snapshot(ohlc_data):
    import re, csv, time, random
    import pandas as pd
    from datetime import datetime
    from demo import TrendPredictor
    from rag_agent import RagAgent
    import joblib

    # Predict using ML model
    trend, prob, indicators, _ = TrendPredictor(ohlc_data).predict()
    last_candle = ohlc_data[-1]
    new_row_data = {**indicators}

    # Load decision tree rules
    try:
        tree_rules = joblib.load("tree_rules.pkl")
    except:
        print("❌ Failed to load decision tree rules.")
        tree_rules = []

    # Apply RAG for similarity search
    rag = RagAgent()
    similar_cases, distances, predicted_trend = rag.query(new_row_data)

    # ---- 🧠 Final decision logic ----
    final_trend = predicted_trend.lower()  # Use RAG as base
    tree_supports = [line for line in tree_rules if final_trend in line.lower()]

    if len(tree_supports) < 1:
        final_trend = similar_cases['true_trend'].value_counts().idxmax()
        print("⚠️ Tree rules inconclusive. Randomizing decision.")
        # final_trend = random.choice(["uptrend", "downtrend"])

    # Decide action
    action = "up" if final_trend == "uptrend" else "down"
    click_button(action)

    time.sleep(300)

    # 🧾 Extract trade info from screen
    trade_panel_coordinates = (2181, 926, 2504, 1015)
    trade_info = extract_trade_info_from_panel(panel_coords=trade_panel_coordinates)

    # Determine true result
    true_trend = "uncertain"
    try:
        profit_clean = re.sub(r'[^\d\.\-]', '', trade_info['profit_loss'])
        profit_float = float(profit_clean)
        true_trend = "uptrend" if profit_float == 0.0 else "downtrend"
    except ValueError:
        print("❌ Could not parse profit/loss as a number.")

    # Snapshot
    snapshot = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_candles": len(ohlc_data),
        **last_candle,
        **indicators,
        # Decision Info
        "tree_based_trend": final_trend,
        "rag_prediction": predicted_trend,
        "rag_similarity_1": distances,
        "rag_top_match_trend": similar_cases[['true_trend']],
        "ohlc_series": str(ohlc_data),
        "true_trend": true_trend,
        # Trade info
        "trade_currency_pair": trade_info.get("currency_pair"),
        "trade_invested_amount": trade_info.get("invested_amount"),
        "trade_time_duration": trade_info.get("time_duration"),
        "trade_profit_loss": trade_info.get("profit_loss")
    }

    # Save snapshot
    try:
        df_existing = pd.read_csv("rag_snapshots.csv")
        df_updated = pd.concat([df_existing, pd.DataFrame([snapshot])], ignore_index=True)
    except FileNotFoundError:
        df_updated = pd.DataFrame([snapshot])

    df_updated.to_csv("rag_snapshots.csv", index=False)
    print("✅ Snapshot saved to rag_snapshots.csv")

    # Backup OHLC
    with open("rag__ohlc_dump.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["open", "high", "low", "close"])
        writer.writeheader()
        writer.writerows(ohlc_data)
    print("✔️ Raw OHLC data saved to rag__ohlc_dump.csv")

    return true_trend



# def save_snapshot(self,ohlc_data):
#     true_trend="uncertain"
#     from demo import TrendPredictor,IndicatorCalculator
#     from rag_agent import RagAgent
#     trend, prob, indicators, _ = TrendPredictor(ohlc_data).predict()
#     print("Trend Probability",indicators['trend_probability'])
#     print("Trend Score",indicators['trend_score'])



#     if (float(indicators['trend_probability'].strip('%')) < 0) or (float(indicators['trend_score'] ) < 0):
#         click_button('down')
#         time.sleep(120)


#         gpt_result = self.generate_prompt_and_send_to_gpt(indicators, ohlc_data)

#             # 👇 Combine latest OHLC + indicators into a flat dict
#         last_candle = ohlc_data[-1]  # should be a dict
#         new_row_data = {**indicators}

#         # 🧠 Run RAG Agent
#         rag = RagAgent()
#         similar_cases, distances, predicted_trend = rag.query(new_row_data)

#         print("\n🔍 Top Similar Cases:")
#         print(similar_cases[['true_trend']])
#         print("\n🧠 RAG Predicted Trend:", predicted_trend)
#         print("📏 Distances (lower = more similar):", distances)

#         print("\n🤖 GPT Signal Result")
#         print("────────────────────────────")
#         print("Explanation :", gpt_result["explanation"])
#         print("Chance      :", gpt_result["chance"])
#         print("SIGNAL      :", gpt_result["signal"])
#         print("Duration    :", gpt_result["duration"])
#         print("────────────────────────────")
#         print(f"\n📊 Predicted Trend: {indicators['trend_decision']}, Probability: {indicators['trend_probability']}")


        


        
#             # The coordinates you provided for the panel on the screen
#         # format: (left, top, right, bottom)
#         trade_panel_coordinates = (2181, 926, 2504, 1015) 

#         # Call the function to capture the screen and extract the information
#         trade_info = extract_trade_info_from_panel(panel_coords=trade_panel_coordinates)

#         # Print the extracted data in the desired format
#         print("\nExtracted Trade Information:")
#         print(f"  Currency Pair:   {trade_info['currency_pair']}")
#         print(f"  Invested Amount: {trade_info['invested_amount']}")
#         print(f"  Time Duration:   {trade_info['time_duration']}")
#         print(f"  Profit/Loss:     {trade_info['profit_loss']}")

#         #check for profit value.
#         # Clean profit_loss value to just the number
#         try:
#             profit_clean = re.sub(r'[^\d\.\-]', '', trade_info['profit_loss'])  # Remove ₹, +, etc.
#             profit_float = float(profit_clean)

#             if profit_float == 0.0:
#                 true_trend="uptrend"
#             else:
#                 true_trend="downtrend"
#         except ValueError:
#             print("❌ Could not parse profit/loss as a number.")



        
#         # true_trend = input("📥 Enter the TRUE trend (uptrend/downtrend): ").strip().capitalize()

#         snapshot = {
#             "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#             "total_candles": len(ohlc_data),
#             **last_candle,
#             **indicators,
#             # GPT output
#             "gpt_signal": gpt_result.get("signal"),
#             "gpt_chance": gpt_result.get("chance"),
#             "gpt_duration": gpt_result.get("duration"),
#             "gpt_explanation": gpt_result.get("explanation"),
#             # RAG prediction info
#             "rag_prediction": predicted_trend,
#             "rag_similarity_1": distances,
#             "rag_top_match_trend": similar_cases[['true_trend']],
#             # OHLC history and true label
#             "ohlc_series": str(ohlc_data),
#             "true_trend": true_trend
#         }

#         # Save or append to snapshot CSV
#         try:
#             df_existing = pd.read_csv("compound_trade_snapshots.csv")
#             df_updated = pd.concat([df_existing, pd.DataFrame([snapshot])], ignore_index=True)
#         except FileNotFoundError:
#             df_updated = pd.DataFrame([snapshot])

#         df_updated.to_csv("compound_trade_snapshots.csv", index=False)
#         print("✅ Snapshot saved to compound_trade_snapshots.csv")

#         # Save raw OHLC data for backup
#         with open("compound_ohlc_dump.csv", "w", newline="") as f:
#             writer = csv.DictWriter(f, fieldnames=["open", "high", "low", "close"])
#             writer.writeheader()
#             writer.writerows(ohlc_data)
#         print("✔️ Raw OHLC data saved to ohlc_dump.csv")
#     return true_trend





def compound_trade_manager():
    from demo import TradingAnalyzer
    
    prices=[70,128,230,430,788,1444,2645,4846,8879,16265,29797,54587]
    i=0
    while True:
        analyzer = TradingAnalyzer()
        update_price(2310,422,prices[i])
        time.sleep(3)
        chart_selector()
        time.sleep(3)
        chart_dragger()
        time.sleep(3)
        ohlc_data = analyzer.run()
        if len(ohlc_data) < 40:
            print("Not enough candles data so skipping this round.")
            continue
        trend=save_snapshot(ohlc_data)
        if trend=="downtrend":
            i+=1
        elif trend=="uptrend":
            i=0
        
        if i==11:
            print("Compound Trading Successfull.......")
            break




time.sleep(5)
compound_trade_manager()


