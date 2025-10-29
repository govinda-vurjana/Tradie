# Enhanced autotrade_m.py with Data-Driven Decision Making
import pyautogui
import time
import pyperclip
import random
import pytesseract
import cv2
import numpy as np
from PIL import ImageGrab, ImageOps, Image, ImageEnhance
import os
import datetime
import re
import pandas as pd
import numpy as np
from openai import OpenAI
import json
import csv
from datetime import datetime
import warnings
import keyboard
import threading
import pyttsx3
import logging
warnings.filterwarnings('ignore')

# Import the data analysis system and configuration
from data_analysis_enhancement import TradingDataAnalyzer
from trading_config import TradingConfig

# Configuration
config = TradingConfig()
pytesseract.pytesseract.tesseract_cmd = config.FILE_PATHS['tesseract_path']

class EnhancedAutoTrader:
    def __init__(self):
        # Ensure data directories exist
        self._setup_data_directories()
        
        self.data_analyzer = TradingDataAnalyzer()
        self.trading_history = []
        self.initial_trades = 10  # Number of initial trades before applying strict thresholds
        self.trade_count = 0      # Track number of trades taken
        self.adaptive_weights = config.DEFAULTS['adaptive_weights'].copy()
        self.optimal_confidence_threshold = config.DEFAULTS['confidence_threshold']
        self.best_trading_hours = []
        self.best_market_regimes = []
        self.stop_flag = threading.Event()  # Add stop flag for keyboard control
        
        # Initialize text-to-speech engine
        self.tts_engine = pyttsx3.init()
        self.setup_voice()
        
        # Setup logging
        self.setup_logging()
        
        # Load historical insights
        self.load_trading_insights()
        
        # Initial voice announcement
        self.speak("Trading system initialized. Starting in learning mode.")
        self.log("SYSTEM", "Trading system initialized in learning mode")
    
    def _setup_data_directories(self):
        """Ensure all required data directories exist."""
        os.makedirs(config.DATA_DIR, exist_ok=True)
        os.makedirs(config.TRADE_HISTORY_DIR, exist_ok=True)
        os.makedirs(config.LOGS_DIR, exist_ok=True)
        os.makedirs(config.BACKUPS_DIR, exist_ok=True)
    
    def setup_logging(self):
        """Set up logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(config.FILE_PATHS['trading_log']),
                logging.StreamHandler()
            ]
        )
    
    def log(self, level, message):
        """Log a message with the specified level."""
        logger = getattr(logging, level.upper(), logging.INFO)
        logging.log(logger, f"{level.upper()}: {message}")
    
    def setup_voice(self):
        """Setup text-to-speech voice properties"""
        try:
            voices = self.tts_engine.getProperty('voices')
            if voices:
                # Use female voice if available, otherwise default
                for voice in voices:
                    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
            
            # Set speech rate and volume
            self.tts_engine.setProperty('rate', 180)  # Speed of speech
            self.tts_engine.setProperty('volume', 0.8)  # Volume level (0.0 to 1.0)
        except Exception as e:
            print(f"⚠️ Voice setup error: {e}")
    
    def speak(self, text):
        """Convert text to speech"""
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            print(f"⚠️ Speech error: {e}")
    
    def load_trading_insights(self):
        """Load insights from historical data analysis"""
        try:
            print("🔍 Loading trading insights from historical data...")
            self.speak("Loading trading insights from historical data")
            
            # Run analysis if data exists
            if os.path.exists(config.FILE_PATHS['trade_snapshots']):
                try:
                    self.data_analyzer.load_and_clean_data()
                    self.log("INFO", f"Loaded historical data from {config.FILE_PATHS['trade_snapshots']}")
                except Exception as e:
                    self.log("ERROR", f"Failed to load historical data: {str(e)}")
                
                # Get optimal parameters
                self.optimal_confidence_threshold = self.get_optimal_confidence_threshold()
                self.best_trading_hours = self.get_best_trading_hours()
                self.best_market_regimes = self.get_best_market_regimes()
                
                print(f"✅ Loaded insights:")
                print(f"   Optimal confidence threshold: {self.optimal_confidence_threshold:.3f}")
                print(f"   Best trading hours: {self.best_trading_hours}")
                print(f"   Best market regimes: {self.best_market_regimes}")
            else:
                print("⚠️ No historical data found, using default parameters")
                self.speak("No historical data found, using default parameters")
                
        except Exception as e:
            print(f"⚠️ Error loading insights: {e}, using defaults")
            self.speak("Error loading insights, using default parameters")
    
    def get_optimal_confidence_threshold(self):
        """Get optimal confidence threshold from historical data"""
        try:
            if 'final_decision_score' in self.data_analyzer.data.columns and 'is_profitable' in self.data_analyzer.data.columns:
                thresholds = np.arange(0.5, 0.95, 0.05)
                optimal_threshold = 0.6
                best_win_rate = 0
                
                for threshold in thresholds:
                    high_confidence_trades = self.data_analyzer.data[self.data_analyzer.data['final_decision_score'] >= threshold]
                    if len(high_confidence_trades) > 0:
                        win_rate = (high_confidence_trades['is_profitable'].sum() / len(high_confidence_trades)) * 100
                        if win_rate > best_win_rate:
                            best_win_rate = win_rate
                            optimal_threshold = threshold
                
                return optimal_threshold
        except:
            pass
        return 0.6  # Default
    
    def get_best_trading_hours(self):
        """Get best trading hours from historical data"""
        try:
            if 'hour' in self.data_analyzer.data.columns and 'is_profitable' in self.data_analyzer.data.columns:
                hourly_performance = self.data_analyzer.data.groupby('hour')['is_profitable'].mean()
                best_hours = hourly_performance[hourly_performance > hourly_performance.mean()].index.tolist()
                return best_hours
        except:
            pass
        return config.DEFAULTS['trading_hours']  # Default: 24/7 trading to learn optimal hours
    
    def get_best_market_regimes(self):
        """Get best market regimes from historical data"""
        try:
            if 'market_regime' in self.data_analyzer.data.columns and 'is_profitable' in self.data_analyzer.data.columns:
                regime_performance = self.data_analyzer.data.groupby('market_regime')['is_profitable'].mean()
                best_regimes = regime_performance[regime_performance > regime_performance.mean()].index.tolist()
                return best_regimes
        except:
            pass
        return ['trending', 'ranging']  # Default best regimes
    
    def should_trade_now(self):
        """Determine if current time is optimal for trading"""
        # If no historical data exists, trade 24/7 to learn optimal hours
        if not os.path.exists(config.FILE_PATHS['trade_snapshots']) or len(self.best_trading_hours) == 24:
            return True
        
        # Once we have data, use learned optimal hours
        current_hour = datetime.now().hour
        return current_hour in self.best_trading_hours
    
    def adaptive_interval_calculation(self, market_conditions):
        """Calculate adaptive trading interval based on market conditions"""
        base_interval = config.DEFAULTS['base_interval']  # 2 minutes base
        
        # Adjust based on market regime
        if market_conditions.get('market_regime') == 'volatile':
            base_interval = 60  # 1 minute for volatile markets
        elif market_conditions.get('market_regime') == 'trending':
            base_interval = 90  # 1.5 minutes for trending markets
        
        # Adjust based on volatility
        volatility = market_conditions.get('volatility_proxy', 0.5)
        if volatility > 0.7:
            base_interval = int(base_interval * 0.7)  # Faster trading in high volatility
        
        # Adjust based on confidence
        confidence = market_conditions.get('final_decision_score', 0.5)
        if confidence > 0.8:
            base_interval = int(base_interval * 0.8)  # Faster trading with high confidence
        
        return max(base_interval, config.DEFAULTS['min_interval'])  # Minimum 30 seconds
    
    def keyboard_listener(self):
        """Listen for 'q' key press to stop trading"""
        try:
            print("🎹 Keyboard listener active - Press 'q' to stop trading")
            keyboard.wait('q')
            print("\n🛑 'Q' key detected! Stopping trading system...")
            self.stop_flag.set()
        except Exception as e:
            print(f"⚠️ Keyboard listener error: {e}")
    
    def start_keyboard_listener(self):
        """Start keyboard listener in separate thread"""
        keyboard_thread = threading.Thread(target=self.keyboard_listener)
        keyboard_thread.daemon = True
        keyboard_thread.start()
        return keyboard_thread
    
    def update_price(self, new_price, delay=None):
        """Updates the price in a browser field using copy-paste."""
        x, y = config.get_price_input_coords()
        if delay is None:
            delay = config.TIMING['price_update_delay']
        
        pyautogui.click(x, y)
        time.sleep(config.TIMING['click_delay'])
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(config.TIMING['hotkey_delay'])
        pyperclip.copy(str(new_price))
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(config.TIMING['paste_delay'])
    
    def chart_selector(self, delay=None):
        """Clicks the '+' button to open chart options, waits, then selects a random chart."""
        if delay is None:
            delay = config.TIMING['chart_selector_delay']
        
        plusx, plusy = config.get_chart_plus_coords()
        charts = config.get_chart_options()
        
        pyautogui.click(plusx, plusy)
        time.sleep(delay)
        
        chart_index = random.randint(0, len(charts) - 1)
        chart_x, chart_y = charts[chart_index]
        pyautogui.click(chart_x, chart_y)
        time.sleep(delay)
        
        print(f"Selected chart index: {chart_index}, coordinates: ({chart_x}, {chart_y})")
    
    def chart_dragger(self, delay=None):
        """Double-clicks on a chart at (x1, y), then drags it horizontally to (x2, y)."""
        if delay is None:
            delay = config.TIMING['chart_dragger_delay']
        
        x1, x2, y = config.get_chart_dragger_coords()
        duration = config.CHART_DRAGGER['duration']
        
        pyautogui.moveTo(x1, y)
        pyautogui.doubleClick()
        time.sleep(delay)
        pyautogui.dragTo(x2, y, duration=duration, button='left')
    
    def preprocess_gray(self, image: Image.Image) -> Image.Image:
        """Convert to grayscale and apply slight contrast boost."""
        return ImageOps.autocontrast(image.convert("L"))
    
    def ocr_clean(self, image: Image.Image, whitelist="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ:/₹.+-, ") -> str:
        config = f'--psm 7 -c tessedit_char_whitelist="{whitelist}"'
        text = pytesseract.image_to_string(image, config=config).strip()
        return text
    
    def clean_profit_loss(self, raw_text: str) -> str:
        """Cleans the profit/loss OCR output by fixing misread dots and symbols."""
        raw_text = re.sub(r'[₹$€,]', '', raw_text)
        numbers = re.findall(r'\d+', raw_text)
        
        if len(numbers) == 0:
            return "N/A"
        if len(numbers) == 1:
            return f"{numbers[0]} ₹"
        
        if len(numbers[-1]) == 2:
            whole = "".join(numbers[:-1])
            decimal = numbers[-1]
        else:
            whole = "".join(numbers[:-1])
            decimal = numbers[-1][:2]
        
        final_number = f"{whole}.{decimal}"
        return f"{final_number} ₹"
    
    def clean_invested_amount(self, raw_text: str) -> str:
        """Cleans the invested amount OCR output."""
        raw_text = re.sub(r'[₹$€,]', '', raw_text)
        raw_text = re.sub(r'[^\d]', '', raw_text)
        
        if not raw_text:
            return "N/A"
        
        if len(raw_text) > 5 and raw_text.endswith('2'):
            raw_text = raw_text[:-1]
        
        return raw_text
    
    def extract_trade_info_from_panel(self, panel_coords: tuple) -> dict:
        """Extract trade information from the trading panel."""
        if panel_coords is None:
            panel_coords = config.get_trade_panel_coords()
        
        left, top, right, bottom = panel_coords
        img = pyautogui.screenshot(region=(left, top, right - left, bottom - top))
        
        os.makedirs(config.FILE_PATHS['trade_images'], exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = f"{config.FILE_PATHS['trade_images']}trade_panel_{timestamp}.png"
        img.save(path)
        print(f"[*] Saved panel image: {path}")
        
        w, h = img.size
        
        # Define smart ROIs using config
        ocr_regions = config.OCR_REGIONS
        currency_roi = (w * ocr_regions['currency']['x_ratio'], 
                       h * ocr_regions['currency']['y_ratio'],
                       w * (ocr_regions['currency']['x_ratio'] + ocr_regions['currency']['width_ratio']),
                       h * (ocr_regions['currency']['y_ratio'] + ocr_regions['currency']['height_ratio']))
        
        invested_roi = (w * ocr_regions['invested']['x_ratio'],
                       h * ocr_regions['invested']['y_ratio'],
                       w * (ocr_regions['invested']['x_ratio'] + ocr_regions['invested']['width_ratio']),
                       h * (ocr_regions['invested']['y_ratio'] + ocr_regions['invested']['height_ratio']))
        
        duration_roi = (w * ocr_regions['duration']['x_ratio'],
                       h * ocr_regions['duration']['y_ratio'],
                       w * (ocr_regions['duration']['x_ratio'] + ocr_regions['duration']['width_ratio']),
                       h * (ocr_regions['duration']['y_ratio'] + ocr_regions['duration']['height_ratio']))
        
        result_roi = (w * ocr_regions['result']['x_ratio'],
                     h * ocr_regions['result']['y_ratio'],
                     w * (ocr_regions['result']['x_ratio'] + ocr_regions['result']['width_ratio']),
                     h * (ocr_regions['result']['y_ratio'] + ocr_regions['result']['height_ratio']))
        
        def get_text(roi, label, whitelist) -> str:
            crop = img.crop(roi)
            gray = self.preprocess_gray(crop)
            raw = self.ocr_clean(gray, whitelist)
            print(f"[{label}] Raw OCR: {raw!r}")
            return raw
        
        # Run OCRs
        currency_raw = get_text(currency_roi, "currency", "ABCDEFGHIJKLMNOPQRSTUVWXYZ/")
        duration_raw = get_text(duration_roi, "duration", "0123456789:")
        invested_raw = get_text(invested_roi, "invested", "0123456789₹")
        result_raw = get_text(result_roi, "result", "0123456789₹.+-")
        
        # Parse clean values
        currency_match = re.search(r'[A-Z]{3}/[A-Z]{3}', currency_raw)
        currency_pair = currency_match.group(0) if currency_match else currency_raw
        
        duration_match = re.search(r'\d{2}:\d{2}:\d{2}', duration_raw) or re.search(r'\d{2}:\d{2}', duration_raw)
        duration = duration_match.group(0) if duration_match else duration_raw
        
        invest_match = re.search(r'\d+\s?₹', invested_raw)
        invested_amount = invest_match.group(0) if invest_match else invested_raw
        
        profit_loss = self.clean_profit_loss(result_raw)
        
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
    
    def click_button(self, action):
        """Automated click function."""
        coords = config.get_trading_button_coords(action)
        if coords:
            pyautogui.click(*coords)
            print(f"✅ Clicked {action} button.")
        else:
            print(f"❌ Invalid action: {action}")
    
    def detect_market_regime(self, ohlc_data, indicators):
        """Detect if market is trending, ranging, or volatile."""
        if len(ohlc_data) < 20:
            return "unknown"
        
        closes = [c['close'] for c in ohlc_data[-20:]]
        returns = np.diff(closes) / closes[:-1]
        
        # Calculate volatility
        volatility = np.std(returns) * np.sqrt(252)
        
        # Calculate trend strength using ADX-like measure
        price_changes = np.diff(closes)
        trend_strength = abs(np.sum(price_changes)) / np.sum(np.abs(price_changes))
        
        # Market regime classification
        if volatility > 0.3:
            return "volatile"
        elif trend_strength > 0.6:
            return "trending"
        else:
            return "ranging"
    
    def calculate_risk_score(self, indicators, market_regime):
        """Calculate risk score for position sizing."""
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
        
        return min(base_risk, 2.0)
    
    def adaptive_learning_update(self, decision_metrics, trade_result, historical_performance):
        """Update decision weights based on trade outcomes."""
        # Simple reinforcement learning update
        if trade_result > 0:  # Profitable trade
            # Increase weights for successful decision factors
            if decision_metrics.get('gpt_signal') == decision_metrics.get('final_action'):
                self.adaptive_weights['gpt'] = min(self.adaptive_weights['gpt'] * 1.05, 0.6)
            if decision_metrics.get('indicator_trend') == decision_metrics.get('final_action'):
                self.adaptive_weights['indicators'] = min(self.adaptive_weights['indicators'] * 1.05, 0.6)
            if decision_metrics.get('rag_prediction') == decision_metrics.get('final_action'):
                self.adaptive_weights['rag'] = min(self.adaptive_weights['rag'] * 1.05, 0.6)
        else:  # Losing trade
            # Decrease weights for failed decision factors
            if decision_metrics.get('gpt_signal') == decision_metrics.get('final_action'):
                self.adaptive_weights['gpt'] = max(self.adaptive_weights['gpt'] * 0.95, 0.2)
            if decision_metrics.get('indicator_trend') == decision_metrics.get('final_action'):
                self.adaptive_weights['indicators'] = max(self.adaptive_weights['indicators'] * 0.95, 0.2)
            if decision_metrics.get('rag_prediction') == decision_metrics.get('final_action'):
                self.adaptive_weights['rag'] = max(self.adaptive_weights['rag'] * 0.95, 0.2)
        
        # Normalize weights
        total_weight = sum(self.adaptive_weights.values())
        for key in self.adaptive_weights:
            self.adaptive_weights[key] /= total_weight
        
        print(f"🔄 Updated adaptive weights: {self.adaptive_weights}")
    
    def save_snapshot(self, ohlc_data):
        """Enhanced save_snapshot with adaptive learning."""
        import re, csv, time
        import pandas as pd
        from datetime import datetime
        from demo import TrendPredictor
        # RAG disabled for now
        
        # Check if current time is optimal for trading
        if not self.should_trade_now():
            current_hour = datetime.now().hour
            print(f"⏰ Current time ({current_hour}:00) not optimal for trading")
            print(f"   Best trading hours: {self.best_trading_hours}")
            self.log("INFO", f"Not trading - current hour {current_hour} not in optimal hours")
            return False, "uncertain"
        
        true_trend = "uncertain"
        compound = False
        trend, prob, indicators, _ = TrendPredictor(ohlc_data).predict()
        last_candle = ohlc_data[-1]
        new_row_data = {**indicators}
        
        print("Trend Probability:", indicators['trend_probability'])
        print("Trend Score:", indicators['trend_score'])
        
        # Rule-based trading only (GPT and RAG disabled)
        gpt_result = {"signal": "", "chance": "0%"}
        
        # 🧠 Enhanced Decision Logic with Adaptive Weighting
        gpt_signal = gpt_result.get("signal", "").strip().upper()
        gpt_confidence = float(gpt_result.get("chance", "0").replace("%", "")) / 100.0
        indicator_trend = indicators['trend_decision'].lower().strip()
        indicator_prob = float(indicators['trend_probability'].replace("%", "")) / 100.0
        
        # Set default values for RAG (disabled)
        rag_trend = "neutral"
        rag_confidence = 0.5
        
        # 🎯 Market Regime Detection
        market_regime = self.detect_market_regime(ohlc_data, indicators)
        risk_score = self.calculate_risk_score(indicators, market_regime)
        
        print(f"\n🌍 Market Regime: {market_regime.upper()}")
        print(f"⚠️ Risk Score: {risk_score:.2f}")
        print(f"🔄 Adaptive Weights: GPT={self.adaptive_weights['gpt']:.3f}, Indicators={self.adaptive_weights['indicators']:.3f}, RAG={self.adaptive_weights['rag']:.3f}")
        
        # Simplified Rule-Based Decision Matrix
        decision_matrix = {
            "up": 0.0,
            "down": 0.0,
            "uncertain": 0.0
        }
        
        # Focus only on technical indicators
        indicator_weight = 1.0  # Full weight to indicators
        
        # Technical Indicators Only
        if indicator_trend == "uptrend":
            decision_matrix["up"] = indicator_prob
        elif indicator_trend == "downtrend":
            decision_matrix["down"] = indicator_prob
        else:
            decision_matrix["uncertain"] = 0.8  # High uncertainty for sideways markets
        
        # Uncertainty based on indicator strength
        if indicator_prob < 0.6:
            decision_matrix["uncertain"] += 0.2  # Higher uncertainty for weak signals
            
        # Market regime adjustments
        if market_regime == "volatile":
            decision_matrix["uncertain"] += 0.3  # Be more cautious in volatile markets
        elif market_regime == "ranging":
            decision_matrix["uncertain"] += 0.2  # Be cautious in ranging markets
        
        # 🏆 Final Decision with Adaptive Confidence Thresholds
        max_score = max(decision_matrix.values())
        max_action = max(decision_matrix, key=decision_matrix.get)
        
        # Adaptive threshold based on trade experience
        if self.trade_count < self.initial_trades:
            # Start with lower threshold for initial trades
            dynamic_threshold = max(0.4, self.optimal_confidence_threshold * 0.8)
            print(f"🎓 Learning mode: Reduced threshold to {dynamic_threshold:.3f} for initial trades")
        else:
            # Use learned optimal threshold after initial learning phase
            dynamic_threshold = self.optimal_confidence_threshold
        
        # Voice announcement for decision matrix
        decision_text = (
            f"Trend Probability: {indicators['trend_probability']}. "
            f"Trend Score: {indicators['trend_score']}. "
            f"Market Regime: {market_regime.upper()}. "
            f"Risk Score: {risk_score:.2f}. "
            f"Decision Matrix: "
            f"UP: {decision_matrix['up']:.3f}, "
            f"DOWN: {decision_matrix['down']:.3f}, "
            f"UNCERTAIN: {decision_matrix['uncertain']:.3f}. "
            f"Threshold: {dynamic_threshold:.3f}."
        )
        
        print(f"\n🎯 Decision Matrix Scores:")
        for action, score in decision_matrix.items():
            print(f"  {action.upper()}: {score:.3f}")
        print(f"📊 Adaptive Threshold: {dynamic_threshold:.3f}")
        
        if max_score >= dynamic_threshold:
            final_action = max_action
            confidence_level = "HIGH" if max_score >= 0.8 else "MEDIUM" if max_score >= 0.65 else "LOW"
            print(f"✅ Decision: {final_action.upper()} (Confidence: {confidence_level})")
            
            # Voice announcement for trade execution
            trade_action = "BUY" if final_action == "up" else "SELL"
            self.speak(f"{confidence_level} confidence {trade_action} signal. Executing trade.")
            
            # Increment trade count
            self.trade_count += 1
            
        else:
            final_action = "uncertain"
            print(f"⚠️ No action - confidence {max_score:.3f} below threshold {dynamic_threshold:.3f}")
            
            # Voice announcement for no trade
            if random.random() < 0.3:  # Only announce some no-trade decisions to avoid being too verbose
                self.speak("No clear trading opportunity. Waiting for better signals.")
                
        # Speak the decision matrix summary
        self.speak(decision_text)
        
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
                "trending": 1.2,
                "ranging": 0.8,
                "volatile": 0.6
            }.get(market_regime, 1.0)
            
            # Risk score adjustment
            risk_adjustment = 1.0 / risk_score
            
            position_size = base_position * confidence_multiplier * volatility_adjustment * regime_multiplier * risk_adjustment
            
            print(f"📈 Position Size Multiplier: {position_size:.2f}")
            
            # Execute trade
            self.click_button(final_action)
        else:
            print("⏸️ No trade executed - waiting for better signals")
        
        # Calculate adaptive trading interval
        market_conditions = {
            'market_regime': market_regime,
            'volatility_proxy': indicators.get('rsi', 50) / 100.0,
            'final_decision_score': max_score
        }
        
        trading_interval = self.adaptive_interval_calculation(market_conditions)
        print(f"⏱️ Next trade in {trading_interval} seconds")
        
        # Wait for trade result
        time.sleep(trading_interval)
        
        # 🧾 Read panel
        trade_panel_coordinates = (2181, 926, 2504, 1015)
        trade_info = self.extract_trade_info_from_panel(panel_coords=trade_panel_coordinates)
        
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
                        profit_msg = f"🎉 Profitable trade! Made {profit_float:.2f} profit. Compound enabled."
                        print(profit_msg)
                        self.speak(profit_msg)
                    else:
                        compound = False
                        true_trend = "downtrend" if final_action == "up" else "uptrend"
                        loss_msg = f"📉 Loss trade. Lost {abs(profit_float):.2f}. Compound disabled."
                        print(loss_msg)
                        self.speak(loss_msg)
                    
                    # Update adaptive weights based on trade result (indicator only)
                    decision_metrics = {
                        'gpt_signal': '',
                        'indicator_trend': indicator_trend,
                        'final_action': final_action
                    }
                    self.adaptive_learning_update(decision_metrics, profit_float, {})
            else:
                compound = False
                true_trend = "downtrend" if final_action == "up" else "uptrend" if final_action == "down" else "uncertain"
        
        except Exception as e:
            print(f"❌ Could not parse profit/loss: {e}")
            true_trend = "uncertain"
            compound = False
        
        # 📸 Enhanced Snapshot with Adaptive Learning Metrics
        snapshot = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_candles": len(ohlc_data),
            **last_candle,
            **indicators,
            # Adaptive Learning Metrics
            "adaptive_gpt_weight": self.adaptive_weights['gpt'],
            "adaptive_indicator_weight": self.adaptive_weights['indicators'],
            "adaptive_confidence_threshold": dynamic_threshold,
            # Decision Metrics
            "gpt_signal": gpt_signal,
            "gpt_confidence": gpt_confidence,
            "indicator_trend": indicator_trend,
            "indicator_probability": indicator_prob,
            "decision_matrix_up": decision_matrix["up"],
            "decision_matrix_down": decision_matrix["down"],
            "decision_matrix_uncertain": decision_matrix["uncertain"],
            "final_decision_score": max_score,
            "final_action": final_action,
            # Market Analysis
            "market_regime": market_regime,
            "risk_score": risk_score,
            "trading_interval": trading_interval,
            # Result
            "true_trend": true_trend,
            "compound_enabled": compound,
            # Trade Info
            "trade_currency_pair": trade_info.get("currency_pair"),
            "trade_invested_amount": trade_info.get("invested_amount"),
            "trade_time_duration": trade_info.get("time_duration"),
            "trade_profit_loss": trade_info.get("profit_loss")
        }
        
        # Save enhanced snapshot
        try:
            snapshot_file = config.FILE_PATHS['trade_snapshots']
            backup_dir = config.BACKUPS_DIR
            
            # Create backup of existing file if it exists
            if os.path.exists(snapshot_file):
                backup_file = os.path.join(backup_dir, f"enhanced_trade_snapshots_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
                import shutil
                shutil.copy2(snapshot_file, backup_file)
                self.log("INFO", f"Created backup at {backup_file}")
                
                df_existing = pd.read_csv(snapshot_file)
                df_updated = pd.concat([df_existing, pd.DataFrame([snapshot])], ignore_index=True)
            else:
                df_updated = pd.DataFrame([snapshot])
            
            # Save the updated data
            df_updated.to_csv(snapshot_file, index=False)
            self.log("INFO", f"Saved trade snapshot to {snapshot_file}")
            print(f"✅ Enhanced snapshot saved to {snapshot_file}")
            
            # Periodically analyze and report performance
            if len(df_updated) % 5 == 0:  # Every 5 trades
                self.analyze_and_report_performance(df_updated)
            
            # Save OHLC data
            self.save_ohlc_data(ohlc_data)
                
        except Exception as e:
            error_msg = f"Error saving trade data: {str(e)}"
            self.log("ERROR", error_msg)
            print(f"❌ {error_msg}")
            self.speak("Warning: Could not save trade data.")
            return False, "uncertain"
            
        return compound, true_trend
    
    def save_ohlc_data(self, ohlc_data):
        """Save OHLC data to file."""
        try:
            ohlc_file = config.FILE_PATHS['ohlc_dump']
            
            # If file exists, append only new data
            if os.path.exists(ohlc_file):
                existing_data = pd.read_csv(ohlc_file)
                existing_timestamps = set(existing_data.get('timestamp', []))
                
                # Filter out duplicates
                new_data = [candle for candle in ohlc_data 
                           if 'timestamp' in candle and candle['timestamp'] not in existing_timestamps]
                
                if new_data:
                    df_updated = pd.concat([existing_data, pd.DataFrame(new_data)], ignore_index=True)
                    df_updated.to_csv(ohlc_file, index=False)
                    self.log("INFO", f"Appended {len(new_data)} new OHLC records to {ohlc_file}")
            else:
                # Create new file with all data
                df = pd.DataFrame(ohlc_data)
                df.to_csv(ohlc_file, index=False)
                self.log("INFO", f"Created new OHLC data file at {ohlc_file}")
                
            print(f"✔️ OHLC data saved to {ohlc_file}")
            
        except Exception as e:
            self.log("ERROR", f"Error saving OHLC data: {str(e)}")
    
    def analyze_and_report_performance(self, df):
        """Analyze and report trading performance."""
        try:
            total_trades = len(df)
            
            # Calculate win rate
            winning_trades = len(df[df['trade_profit_loss'].apply(
                lambda x: float(re.sub(r'[^\d.\-]', '', str(x) or '0')) > 0
            )])
            win_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0
            
            # Calculate average profit/loss
            df['profit_numeric'] = df['trade_profit_loss'].apply(
                lambda x: float(re.sub(r'[^\d.\-]', '', str(x) or '0'))
            )
            avg_profit = df['profit_numeric'].mean()
            
            # Generate performance report
            perf_report = (
                f"📊 Performance Report (Last {total_trades} Trades):\n"
                f"   • Win Rate: {win_rate:.1f}% ({winning_trades}/{total_trades})\n"
                f"   • Avg. P/L: {avg_profit:+.2f}\n"
                f"   • Best Trade: {df['profit_numeric'].max():.2f}\n"
                f"   • Worst Trade: {df['profit_numeric'].min():.2f}"
            )
            
            print(f"\n{perf_report}")
            self.log("PERFORMANCE", perf_report.replace("\n", " "))
            
            # Speak a summary
            if total_trades % 10 == 0:  # Only speak every 10 trades to avoid being too verbose
                self.speak(
                    f"Performance update. Win rate is {win_rate:.1f} percent. "
                    f"Average profit is {avg_profit:+.2f}."
                )
                
        except Exception as e:
            self.log("ERROR", f"Error generating performance report: {str(e)}")
    
    def compound_trade_manager(self):
        """Enhanced compound trade manager with adaptive intervals."""
        from demo import TradingAnalyzer
        
        prices = config.COMPOUND_PRICES
        i = 0
        
        print("🚀 Starting Enhanced Compound Trading Manager...")
        print(f"⏰ Best trading hours: {self.best_trading_hours}")
        print(f"🎯 Optimal confidence threshold: {self.optimal_confidence_threshold:.3f}")
        print(f"🌍 Best market regimes: {self.best_market_regimes}")
        
        self.speak("Starting Enhanced Compound Trading Manager")
        
        # Start keyboard listener for 'q' key stopping
        keyboard_thread = self.start_keyboard_listener()
        
        while not self.stop_flag.is_set():
            # Check if stop flag is set
            if self.stop_flag.is_set():
                break
                
            # Check if current time is optimal for trading
            if not self.should_trade_now():
                print(f"⏰ Waiting for optimal trading time... Current: {datetime.now().hour}:00")
                time.sleep(config.TIMING['wait_for_optimal_time'])
                continue
            
            analyzer = TradingAnalyzer()
            self.speak("Scanning market data")
            self.update_price(prices[i])
            time.sleep(3)
            self.chart_selector()
            time.sleep(3)
            self.chart_dragger()
            time.sleep(3)
            
            self.speak("Analyzing candles")
            ohlc_data = analyzer.run()
            if len(ohlc_data) < config.TIMING['minimum_candles']:
                print("Not enough candles data so skipping this round.")
                self.speak("Not enough candle data, skipping this round")
                continue
            
            compound, trend = self.save_snapshot(ohlc_data)
            
            if compound and trend != "uncertain":
                i += 1
                print(f"🎯 Compound level {i} achieved!")
                self.speak(f"Compound level {i} achieved")
            else:
                i = 0
                print("🔄 Resetting to compound level 0")
                self.speak("Resetting to compound level zero")
            
            if i == 11:
                print("🎉 Compound Trading Successful!")
                self.speak("Compound Trading Successful! Mission accomplished!")
                break
            
            # Check stop flag before continuing
            if self.stop_flag.is_set():
                break
            
            # Periodic data analysis update
            if os.path.exists(config.FILE_PATHS['trade_snapshots']):
                try:
                    trade_count = len(pd.read_csv(config.FILE_PATHS['trade_snapshots']))
                    if trade_count % 10 == 0:  # Every 10 trades
                        print("🔄 Updating trading insights...")
                        self.log("INFO", "Performing periodic update of trading insights")
                        self.load_trading_insights()
                except Exception as e:
                    self.log("ERROR", f"Error during periodic analysis: {str(e)}")
            else:
                self.log("WARNING", f"Trade snapshots file not found at {config.FILE_PATHS['trade_snapshots']}")
        
        # Trading loop ended
        print("\n🛑 Trading system stopped!")
        print("✅ Keyboard listener terminated")
        self.speak("Trading system stopped")
        
        # Clean up keyboard thread
        if keyboard_thread.is_alive():
            keyboard_thread.join(timeout=1)
    
    def generate_prompt_and_send_to_gpt(self, indicators, ohlc_data):
        """Generate prompt and send to GPT for analysis."""
        # This would be implemented based on your GPT integration
        # For now, return a mock result
        return {
            "signal": "BUY",
            "chance": "75%",
            "duration": "2m",
            "explanation": "Strong bullish momentum detected"
        }


def main():
    """Main function to run the enhanced auto trader."""
    print("🚀 Enhanced Auto Trader Starting...")
    print("=" * 60)
    
    trader = EnhancedAutoTrader()
    trader.speak("Enhanced Auto Trader Starting")
    
    # Run data analysis first
    print("\n📊 Running historical data analysis...")
    trader.speak("Running historical data analysis")
    trader.data_analyzer.run_complete_analysis()
    
    # Start trading
    print("\n🎯 Starting enhanced compound trading...")
    trader.speak("Starting enhanced compound trading")
    time.sleep(5)
    trader.compound_trade_manager()


if __name__ == "__main__":
    main()
