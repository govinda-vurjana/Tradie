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

# # 
def save_snapshot(self, ohlc_data):
    import re, csv, time
    import pandas as pd
    from datetime import datetime
    from demo import TrendPredictor
    from rag_agent import RagAgent

    true_trend = "uncertain"
    compound = False
    trend, prob, indicators, _ = TrendPredictor(ohlc_data).predict()
    last_candle = ohlc_data[-1]
    new_row_data = {**indicators}

    print("Trend Probability:", indicators['trend_probability'])
    print("Trend Score:", indicators['trend_score'])

    # 🧠 GPT + RAG + Indicator checks
    gpt_result = self.generate_prompt_and_send_to_gpt(indicators, ohlc_data)
    rag = RagAgent()
    similar_cases, distances, predicted_trend = rag.query(new_row_data)

    # 🧠 Enhanced Decision Logic with Weighted Scoring
    gpt_signal = gpt_result.get("signal", "").strip().upper()
    gpt_confidence = float(gpt_result.get("chance", "0").replace("%", "")) / 100.0
    indicator_trend = indicators['trend_decision'].lower().strip()
    indicator_prob = float(indicators['trend_probability'].replace("%", "")) / 100.0
    rag_trend = predicted_trend.lower().strip()
    
    # Calculate RAG confidence based on similarity distances
    rag_confidence = 1.0 / (1.0 + np.mean(distances)) if len(distances) > 0 else 0.5

    # 🎯 Market Regime Detection
    market_regime = detect_market_regime(ohlc_data, indicators)
    risk_score = calculate_risk_score(indicators, market_regime)
    
    print(f"\n🌍 Market Regime: {market_regime.upper()}")
    print(f"⚠️ Risk Score: {risk_score:.2f}")
    print("\n🤖 GPT Signal:", gpt_signal, f"(Confidence: {gpt_confidence:.2f})")
    print("📊 Indicator Trend:", indicator_trend, f"(Confidence: {indicator_prob:.2f})")
    print("📚 RAG Prediction:", rag_trend, f"(Confidence: {rag_confidence:.2f})")

    # 🎯 Advanced Weighted Decision Matrix with Market Regime Adaptation
    decision_matrix = {
        "up": 0.0,
        "down": 0.0,
        "uncertain": 0.0
    }
    
    # Dynamic weights based on market regime
    if market_regime == "trending":
        gpt_weight, indicator_weight, rag_weight = 0.35, 0.45, 0.20  # Favor indicators in trends
    elif market_regime == "ranging":
        gpt_weight, indicator_weight, rag_weight = 0.40, 0.30, 0.30  # Balanced approach
    else:  # volatile
        gpt_weight, indicator_weight, rag_weight = 0.50, 0.25, 0.25  # Favor GPT in volatility
    
    # GPT Weighting (market sentiment)
    if gpt_signal == "BUY":
        decision_matrix["up"] += gpt_weight * gpt_confidence
    elif gpt_signal == "SELL":
        decision_matrix["down"] += gpt_weight * gpt_confidence
    
    # Technical Indicators Weighting
    if indicator_trend == "uptrend":
        decision_matrix["up"] += indicator_weight * indicator_prob
    elif indicator_trend == "downtrend":
        decision_matrix["down"] += indicator_weight * indicator_prob
    
    # RAG Weighting (historical patterns)
    if rag_trend == "uptrend":
        decision_matrix["up"] += rag_weight * rag_confidence
    elif rag_trend == "downtrend":
        decision_matrix["down"] += rag_weight * rag_confidence
    
    # 🎲 Advanced Uncertainty Penalties
    # Signal conflicts
    if (gpt_signal == "BUY" and indicator_trend == "downtrend") or \
       (gpt_signal == "SELL" and indicator_trend == "uptrend"):
        decision_matrix["uncertain"] += 0.15
    
    # Low confidence penalties
    if gpt_confidence < 0.6:
        decision_matrix["uncertain"] += 0.1
    if indicator_prob < 0.6:
        decision_matrix["uncertain"] += 0.1
    if rag_confidence < 0.6:
        decision_matrix["uncertain"] += 0.1
    
    # Market regime specific adjustments
    if market_regime == "volatile":
        decision_matrix["uncertain"] += 0.1  # More cautious in volatility
    
    # 🏆 Final Decision with Advanced Confidence Thresholds
    max_score = max(decision_matrix.values())
    max_action = max(decision_matrix, key=decision_matrix.get)
    
    # Dynamic confidence thresholds based on market regime and risk
    base_threshold = 0.6
    regime_adjustment = {
        "trending": 0.0,    # Lower threshold in trends
        "ranging": 0.05,    # Slightly higher in ranges
        "volatile": 0.15    # Much higher in volatility
    }
    risk_adjustment = (risk_score - 1.0) * 0.1
    
    dynamic_threshold = base_threshold + regime_adjustment.get(market_regime, 0.1) + risk_adjustment
    
    print(f"\n🎯 Decision Matrix Scores:")
    for action, score in decision_matrix.items():
        print(f"  {action.upper()}: {score:.3f}")
    print(f"📊 Dynamic Threshold: {dynamic_threshold:.3f}")
    print(f"🌍 Regime Adjustment: {regime_adjustment.get(market_regime, 0.1):.3f}")
    print(f"⚠️ Risk Adjustment: {risk_adjustment:.3f}")
    
    if max_score >= dynamic_threshold:
        final_action = max_action
        confidence_level = "HIGH" if max_score >= 0.8 else "MEDIUM" if max_score >= 0.65 else "LOW"
        print(f"✅ Decision: {final_action.upper()} (Confidence: {confidence_level})")
    else:
        final_action = "uncertain"
        print(f"⚠️ No action - confidence {max_score:.3f} below threshold {dynamic_threshold:.3f}")
    
    # 🚀 Advanced Risk-Managed Position Sizing
    if final_action in ["up", "down"]:
        # Multi-factor position sizing
        base_position = 1.0
        
        # Confidence multiplier
        confidence_multiplier = min(max_score / dynamic_threshold, 1.5)
        
        # Volatility adjustment
        volatility = indicators.get('rsi', 50) / 100.0
        volatility_adjustment = 1.0 - (volatility * 0.3)
        
        # Market regime adjustment
        regime_multiplier = {
            "trending": 1.2,    # Larger positions in trends
            "ranging": 0.8,     # Smaller positions in ranges
            "volatile": 0.6     # Much smaller in volatility
        }.get(market_regime, 1.0)
        
        # Risk score adjustment
        risk_adjustment = 1.0 / risk_score
        
        position_size = base_position * confidence_multiplier * volatility_adjustment * regime_multiplier * risk_adjustment
        
        print(f"📈 Position Size Multiplier: {position_size:.2f}")
        print(f"  - Confidence: {confidence_multiplier:.2f}")
        print(f"  - Volatility: {volatility_adjustment:.2f}")
        print(f"  - Regime: {regime_multiplier:.2f}")
        print(f"  - Risk: {risk_adjustment:.2f}")
        
        # Execute trade
        click_button(final_action)
    else:
        print("⏸️ No trade executed - waiting for better signals")

    # Wait for trade result
    time.sleep(120)

    # 🧾 Read panel
    trade_panel_coordinates = (2181, 926, 2504, 1015)
    trade_info = extract_trade_info_from_panel(panel_coords=trade_panel_coordinates)

    print("\n📈 Extracted Trade Info:")
    for k, v in trade_info.items():
        print(f"{k}: {v}")

    try:
        profit_clean = re.sub(r'[^\d\.\-]', '', trade_info['profit_loss'])
        profit_float = float(profit_clean)
        
        # Enhanced result analysis with learning
        if profit_float != 0.0:
            if final_action == "uncertain":
                compound = False
                true_trend = "uncertain"
            else:
                # Trade was executed
                if profit_float > 0:
                    compound = True
                    true_trend = final_action
                    print(f"🎉 Profitable trade! Compound enabled.")
                else:
                    compound = False
                    true_trend = "downtrend" if final_action == "up" else "uptrend"
                    print(f"📉 Loss trade. Compound disabled.")
        else:
            compound = False
            true_trend = "downtrend" if final_action == "up" else "uptrend" if final_action == "down" else "uncertain"

    except Exception as e:
        print(f"❌ Could not parse profit/loss: {e}")
        true_trend = "uncertain"
        compound = False

    # 📸 Enhanced Snapshot with Advanced Decision Metrics
    snapshot = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_candles": len(ohlc_data),
        **last_candle,
        **indicators,
        # Advanced Decision Metrics
        "gpt_signal": gpt_signal,
        "gpt_confidence": gpt_confidence,
        "gpt_chance": gpt_result.get("chance"),
        "gpt_duration": gpt_result.get("duration"),
        "gpt_explanation": gpt_result.get("explanation"),
        "indicator_trend": indicator_trend,
        "indicator_probability": indicator_prob,
        "rag_prediction": rag_trend,
        "rag_confidence": rag_confidence,
        "rag_similarity_1": distances,
        "rag_top_match_trend": similar_cases[['true_trend']],
        # Advanced Decision Matrix Results
        "decision_matrix_up": decision_matrix["up"],
        "decision_matrix_down": decision_matrix["down"],
        "decision_matrix_uncertain": decision_matrix["uncertain"],
        "final_decision_score": max_score,
        "dynamic_threshold": dynamic_threshold,
        "volatility_proxy": volatility,
        # Market Analysis
        "market_regime": market_regime,
        "risk_score": risk_score,
        "gpt_weight": gpt_weight,
        "indicator_weight": indicator_weight,
        "rag_weight": rag_weight,
        # Result
        "true_trend": true_trend,
        "compound_enabled": compound,
        "ohlc_series": str(ohlc_data),
        # Trade Info
        "trade_currency_pair": trade_info.get("currency_pair"),
        "trade_invested_amount": trade_info.get("invested_amount"),
        "trade_time_duration": trade_info.get("time_duration"),
        "trade_profit_loss": trade_info.get("profit_loss")
    }

    # Save enhanced snapshot
    try:
        df_existing = pd.read_csv("enhanced_trade_snapshots.csv")
        df_updated = pd.concat([df_existing, pd.DataFrame([snapshot])], ignore_index=True)
    except FileNotFoundError:
        df_updated = pd.DataFrame([snapshot])

    df_updated.to_csv("enhanced_trade_snapshots.csv", index=False)
    print("✅ Enhanced snapshot saved to enhanced_trade_snapshots.csv")

    # Save raw OHLC data for backup
    with open("enhanced_ohlc_dump.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["open", "high", "low", "close"])
        writer.writeheader()
        writer.writerows(ohlc_data)
    print("✔️ Raw OHLC data saved to enhanced_ohlc_dump.csv")

    return compound, true_trend

    try:
        df_existing = pd.read_csv("compound_trade_snapshots.csv")
        df_updated = pd.concat([df_existing, pd.DataFrame([snapshot])], ignore_index=True)
    except FileNotFoundError:
        df_updated = pd.DataFrame([snapshot])

    df_updated.to_csv("compound_trade_snapshots.csv", index=False)
    print("✅ Snapshot saved to compound_trade_snapshots.csv")

    # Save OHLC
    with open("compound_ohlc_dump.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["open", "high", "low", "close"])
        writer.writeheader()
        writer.writerows(ohlc_data)
    print("✔️ Raw OHLC data saved to compound_ohlc_dump.csv")

    return compound,true_trend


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
        compound,trend=save_snapshot(analyzer,ohlc_data)
        if compound and trend !="upcertain":
            i+=1
        else:
            i=0
        
        if i==11:
            print("Compound Trading Successfull.......")
            break




time.sleep(5)
compound_trade_manager()



# 🚀 Advanced Trading Features
def detect_market_regime(ohlc_data, indicators):
    """Detect if market is trending, ranging, or volatile"""
    if len(ohlc_data) < 20:
        return "unknown"
    
    closes = [c['close'] for c in ohlc_data[-20:]]
    returns = np.diff(closes) / closes[:-1]
    
    # Calculate volatility
    volatility = np.std(returns) * np.sqrt(252)  # Annualized
    
    # Calculate trend strength using ADX-like measure
    price_changes = np.diff(closes)
    trend_strength = abs(np.sum(price_changes)) / np.sum(np.abs(price_changes))
    
    # Market regime classification
    if volatility > 0.3:  # High volatility
        return "volatile"
    elif trend_strength > 0.6:  # Strong trend
        return "trending"
    else:
        return "ranging"

def calculate_risk_score(indicators, market_regime):
    """Calculate risk score for position sizing"""
    base_risk = 1.0
    
    # RSI extremes increase risk
    rsi = indicators.get('rsi', 50)
    if rsi > 80 or rsi < 20:
        base_risk *= 1.5
    
    # High volatility increases risk
    if market_regime == "volatile":
        base_risk *= 1.3
    elif market_regime == "trending":
        base_risk *= 1.1
    
    # MACD divergence increases risk
    macd = indicators.get('macd', 0)
    macd_signal = indicators.get('macd_signal', 0)
    if (macd > 0 and macd_signal < 0) or (macd < 0 and macd_signal > 0):
        base_risk *= 1.2
    
    return min(base_risk, 2.0)  # Cap at 2x

def adaptive_learning_update(decision_metrics, trade_result, historical_performance):
    """Update decision weights based on trade outcomes"""
    # This would implement reinforcement learning to adjust decision weights
    # based on historical performance
    pass



