"""
auto_trader.py  ·  Screenshot → GPT‑4o → BUY/SELL clicker
---------------------------------------------------------
Set OPENAI_API_KEY in your environment or paste it below.
Adjust 'top_left' & 'bottom_right' for your chart window.
"""

import os, time, json, base64
from mimetypes import guess_type
from datetime import datetime, timedelta
import threading
import queue
from typing import Dict, List, Optional, Tuple
import hashlib

import pyautogui               # screenshot + clicking
import cv2, numpy as np        # image processing
from openai import OpenAI      # pip install --upgrade openai

# ──────────────────────────────────────────────────────────
# CONFIG
# ──────────────────────────────────────────────────────────

OPENAI_API_KEY = "sk-proj-YjwC9kmDvvDrnibC_IdARYK9rZB-p4YR91wHsIk5f14VbvxFMycxAoyy0nUCTiqzPdfXH2oHsIk5f14VbvxFMycxAoyy0nUCTiqzPdfXH2o"

# Region of the screen to capture (update for your monitor!)
top_left      = (237, 338)     # x, y
bottom_right  = (2138, 1520)   # x, y

# Mouse positions of your platform's BUY/SELL buttons
button_xy = {
    "BUY":  (2336, 531),
    "SELL": (2336, 690)
}

# Folder structure
SAVE_ROOT       = "dataset"
SCREENSHOT_DIR  = os.path.join(SAVE_ROOT, "screenshots")
CACHE_DIR       = os.path.join(SAVE_ROOT, "cache")
LOG_DIR         = os.path.join(SAVE_ROOT, "logs")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# Performance settings
CACHE_ENABLED = True
BATCH_PROCESSING = True
REAL_TIME_MONITORING = True
PERFORMANCE_TRACKING = True

# ──────────────────────────────────────────────────────────
# OPENAI CLIENT
# ──────────────────────────────────────────────────────────
client = OpenAI(api_key=OPENAI_API_KEY)

# ──────────────────────────────────────────────────────────
# PERFORMANCE TRACKING
# ──────────────────────────────────────────────────────────

class PerformanceTracker:
    def __init__(self):
        self.start_time = time.time()
        self.api_calls = 0
        self.successful_calls = 0
        self.failed_calls = 0
        self.total_response_time = 0
        self.cache_hits = 0
        self.cache_misses = 0
        
    def log_api_call(self, response_time: float, success: bool):
        self.api_calls += 1
        self.total_response_time += response_time
        if success:
            self.successful_calls += 1
        else:
            self.failed_calls += 1
    
    def log_cache(self, hit: bool):
        if hit:
            self.cache_hits += 1
        else:
            self.cache_misses += 1
    
    def get_stats(self) -> Dict:
        uptime = time.time() - self.start_time
        avg_response_time = self.total_response_time / max(self.api_calls, 1)
        success_rate = (self.successful_calls / max(self.api_calls, 1)) * 100
        cache_efficiency = (self.cache_hits / max(self.cache_hits + self.cache_misses, 1)) * 100
        
        return {
            "uptime_seconds": uptime,
            "api_calls": self.api_calls,
            "success_rate": f"{success_rate:.1f}%",
            "avg_response_time": f"{avg_response_time:.2f}s",
            "cache_efficiency": f"{cache_efficiency:.1f}%",
            "cache_hits": self.cache_hits,
            "cache_misses": self.cache_misses
        }

# Global performance tracker
perf_tracker = PerformanceTracker()

# ──────────────────────────────────────────────────────────
# CACHING SYSTEM
# ──────────────────────────────────────────────────────────

class ImageCache:
    def __init__(self, cache_dir: str, max_size: int = 100):
        self.cache_dir = cache_dir
        self.max_size = max_size
        self.cache_index = {}
        self.load_cache_index()
    
    def get_image_hash(self, image_path: str) -> str:
        """Generate hash for image content"""
        with open(image_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    def get_cache_key(self, image_hash: str, prompt: str) -> str:
        """Generate cache key from image hash and prompt"""
        return hashlib.sha256(f"{image_hash}:{prompt}".encode()).hexdigest()
    
    def get_cached_result(self, image_path: str, prompt: str) -> Optional[Dict]:
        """Get cached result if available"""
        if not CACHE_ENABLED:
            return None
            
        try:
            image_hash = self.get_image_hash(image_path)
            cache_key = self.get_cache_key(image_hash, prompt)
            cache_file = os.path.join(self.cache_dir, f"{cache_key}.json")
            
            if os.path.exists(cache_file):
                # Check if cache is still valid (24 hours)
                if time.time() - os.path.getmtime(cache_file) < 86400:
                    with open(cache_file, 'r') as f:
                        result = json.load(f)
                    perf_tracker.log_cache(True)
                    return result
            
            perf_tracker.log_cache(False)
            return None
        except Exception as e:
            print(f"⚠️ Cache error: {e}")
            return None
    
    def save_to_cache(self, image_path: str, prompt: str, result: Dict):
        """Save result to cache"""
        if not CACHE_ENABLED:
            return
            
        try:
            image_hash = self.get_image_hash(image_path)
            cache_key = self.get_cache_key(image_hash, prompt)
            cache_file = os.path.join(self.cache_dir, f"{cache_key}.json")
            
            # Clean up old cache files if needed
            self._cleanup_cache()
            
            with open(cache_file, 'w') as f:
                json.dump(result, f, indent=2)
                
        except Exception as e:
            print(f"⚠️ Cache save error: {e}")
    
    def _cleanup_cache(self):
        """Remove old cache files if cache gets too large"""
        try:
            cache_files = [f for f in os.listdir(self.cache_dir) if f.endswith('.json')]
            if len(cache_files) > self.max_size:
                # Remove oldest files
                cache_files.sort(key=lambda x: os.path.getmtime(os.path.join(self.cache_dir, x)))
                for old_file in cache_files[:-self.max_size]:
                    os.remove(os.path.join(self.cache_dir, old_file))
        except Exception as e:
            print(f"⚠️ Cache cleanup error: {e}")
    
    def load_cache_index(self):
        """Load existing cache index"""
        try:
            cache_files = [f for f in os.listdir(self.cache_dir) if f.endswith('.json')]
            for cache_file in cache_files:
                cache_path = os.path.join(self.cache_dir, cache_file)
                self.cache_index[cache_file] = os.path.getmtime(cache_path)
        except Exception as e:
            print(f"⚠️ Cache index load error: {e}")

# Initialize cache
image_cache = ImageCache(CACHE_DIR)

# ──────────────────────────────────────────────────────────
# REAL-TIME MONITORING
# ──────────────────────────────────────────────────────────

class RealTimeMonitor:
    def __init__(self, interval: int = 30):
        self.interval = interval
        self.running = False
        self.analysis_queue = queue.Queue()
        self.monitor_thread = None
    
    def start_monitoring(self):
        """Start real-time monitoring in background thread"""
        if not REAL_TIME_MONITORING:
            return
            
        self.running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        print(f"🔄 Real-time monitoring started (interval: {self.interval}s)")
    
    def stop_monitoring(self):
        """Stop real-time monitoring"""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join()
        print("⏹️ Real-time monitoring stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                # Capture screenshot
                img, path = capture_screenshot()
                
                # Analyze chart
                result = self._quick_analysis(path)
                
                # Add to queue for processing
                self.analysis_queue.put({
                    'timestamp': datetime.now().isoformat(),
                    'image_path': path,
                    'result': result
                })
                
                # Wait for next interval
                time.sleep(self.interval)
                
            except Exception as e:
                print(f"⚠️ Monitoring error: {e}")
                time.sleep(5)
    
    def _quick_analysis(self, image_path: str) -> Dict:
        """Quick analysis for real-time monitoring"""
        try:
            # Use cached result if available
            cached = image_cache.get_cached_result(image_path, "quick_analysis")
            if cached:
                return cached
            
            # Quick analysis prompt
            quick_prompt = "Quick analysis: Is this chart showing bullish or bearish momentum? Return JSON with signal (BUY/SELL/UNCERTAIN) and confidence (0-100)."
            
            result = analyse_chart(image_path, quick_prompt)
            
            # Cache result
            image_cache.save_to_cache(image_path, quick_prompt, result)
            
            return result
            
        except Exception as e:
            return {"signal": "UNCERTAIN", "confidence": "0%", "error": str(e)}
    
    def get_latest_analysis(self) -> Optional[Dict]:
        """Get latest analysis result from queue"""
        try:
            return self.analysis_queue.get_nowait()
        except queue.Empty:
            return None

# Initialize real-time monitor
real_time_monitor = RealTimeMonitor()

# ──────────────────────────────────────────────────────────
# UTILITIES
# ──────────────────────────────────────────────────────────

def local_image_to_data_url(path: str) -> str:
    """Encode image file as base‑64 data URL accepted by OpenAI."""
    mime, _ = guess_type(path)
    mime = mime or "application/octet-stream"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def capture_screenshot() -> Tuple[np.ndarray, str]:
    """Capture chart region and return (OpenCV image, file_path)."""
    ts   = time.strftime("%H%M%S")
    path = os.path.join(SCREENSHOT_DIR, f"{ts}.png")
    w, h = bottom_right[0] - top_left[0], bottom_right[1] - top_left[1]

    print("📸  Capturing screenshot …")
    shot = pyautogui.screenshot(region=(top_left[0], top_left[1], w, h))
    shot.save(path)
    img  = cv2.cvtColor(np.array(shot), cv2.COLOR_RGB2BGR)
    print(f"✅  Saved → {path}")
    return img, path


def click_button(signal: str) -> None:
    """Left‑click the BUY or SELL button; ignore UNCERTAIN."""
    signal = signal.upper()
    if signal in button_xy:
        pyautogui.click(*button_xy[signal])
        print(f"🖱️  Clicked {signal} button.")
    else:
        print("⚠️  No click (signal UNCERTAIN).")


def log_analysis_result(result: Dict, image_path: str, prompt: str):
    """Log analysis results for performance tracking"""
    if not PERFORMANCE_TRACKING:
        return
        
    try:
        log_file = os.path.join(LOG_DIR, f"analysis_log_{datetime.now().strftime('%Y%m%d')}.jsonl")
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "image_path": image_path,
            "prompt_length": len(prompt),
            "result": result,
            "performance_stats": perf_tracker.get_stats()
        }
        
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
            
    except Exception as e:
        print(f"⚠️ Logging error: {e}")


# ──────────────────────────────────────────────────────────
# CORE: analyse_chart
# ──────────────────────────────────────────────────────────

def analyse_chart(
    image_path: str,
    user_prompt: str,
    model: str = "gpt-4o"
) -> Dict:
    """Send screenshot + prompt, return dict with explanation/chance/signal/duration."""
    
    # Check cache first
    cached_result = image_cache.get_cached_result(image_path, user_prompt)
    if cached_result:
        print("💾 Using cached result")
        return cached_result
    
    # Start timing
    start_time = time.time()
    
    try:
        data_url = local_image_to_data_url(image_path)

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a trading‑chart assistant.\n"
                    "Return ONLY pure JSON – no markdown – with keys:\n"
                    "{"
                    "  \"explanation\": \"<why you chose the signal>\", "
                    "  \"chance\": \"<integer percent> %\", "
                    "  \"signal\": \"BUY\"|\"SELL\"|\"UNCERTAIN\", "
                    "  \"duration\": \"<recommended trade hold time e.g. 30s,1m,2m,3m,5m,10m>\""
                    "}"
                )
            },
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_prompt},
                    {"type": "image_url", "image_url": {"url": data_url, "detail": "high"}}
                ]
            }
        ]

        completion = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0,
            max_tokens=400
        )

        raw = completion.choices[0].message.content.strip()

        # Clean up GPT's markdown formatting or weird prefixes
        if raw.startswith("```"):
            lines = raw.splitlines()
            raw = "\n".join(line for line in lines if not line.strip().startswith("```")).strip()

        # Parse JSON
        try:
            result = json.loads(raw)
        except json.JSONDecodeError:
            print("💥  Could not parse model JSON. Raw:\n", completion.choices[0].message.content)
            result = {"explanation": "parse_error", "chance": "0%", "signal": "UNCERTAIN", "duration": "UNKNOWN"}

        # Normalise / validate
        conf = int(''.join(filter(str.isdigit, result.get("chance", "0"))))
        sig  = result.get("signal", "").upper()
        dur  = result.get("duration", "UNKNOWN").lower()

        if sig not in ["BUY", "SELL"] or conf < 70:
            sig = "UNCERTAIN"
        result["chance"]   = f"{conf}%"
        result["signal"]   = sig
        result["duration"] = dur
        
        # Cache the result
        image_cache.save_to_cache(image_path, user_prompt, result)
        
        # Log performance
        response_time = time.time() - start_time
        perf_tracker.log_api_call(response_time, True)
        
        return result
        
    except Exception as e:
        # Log performance
        response_time = time.time() - start_time
        perf_tracker.log_api_call(response_time, False)
        
        print(f"💥 Analysis error: {e}")
        return {"explanation": f"error: {str(e)}", "chance": "0%", "signal": "UNCERTAIN", "duration": "UNKNOWN"}


# ──────────────────────────────────────────────────────────
# BATCH PROCESSING
# ──────────────────────────────────────────────────────────

def batch_analyze_charts(image_paths: List[str], prompt: str) -> List[Dict]:
    """Analyze multiple charts in batch for efficiency"""
    if not BATCH_PROCESSING:
        return [analyse_chart(path, prompt) for path in image_paths]
    
    results = []
    batch_size = 3  # OpenAI rate limit consideration
    
    for i in range(0, len(image_paths), batch_size):
        batch = image_paths[i:i + batch_size]
        print(f"🔄 Processing batch {i//batch_size + 1}/{(len(image_paths) + batch_size - 1)//batch_size}")
        
        batch_results = []
        for path in batch:
            try:
                result = analyse_chart(path, prompt)
                batch_results.append(result)
            except Exception as e:
                print(f"⚠️ Batch analysis error for {path}: {e}")
                batch_results.append({"signal": "UNCERTAIN", "chance": "0%", "explanation": f"error: {str(e)}", "duration": "UNKNOWN"})
        
        results.extend(batch_results)
        
        # Rate limiting
        if i + batch_size < len(image_paths):
            time.sleep(2)
    
    return results


# ──────────────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🚀 Enhanced Auto Trader Starting...")
    print("=" * 50)
    
    # Start real-time monitoring
    if REAL_TIME_MONITORING:
        real_time_monitor.start_monitoring()
    
    try:
        print("⏳  Preparing… you have 5 s to focus the chart window.")
        time.sleep(5)
        _, path = capture_screenshot()

        user_prompt = (
            "Explain in detail the info present in the chart, predict the ending candle green or red identify the timeframe "
            "(5 sec, 10 sec, 15 sec, 30 sec, 1 min, etc.).  "
            "Check nearby supports/resistances, consider reversal patterns (hammer, shooting star, etc.), "
            "overbought/oversold conditions, and suggest the approximate time horizon "
            "(next 30 s, 1 min, 2 min, 3 min, 5 min, or 10 min etc) for the trade. "
            "Return pure JSON with keys explanation, chance (int%), signal, and duration."
        )

        res = analyse_chart(path, user_prompt)

        print("\n📊  Analysis Result")
        print("──────────────────────────────")
        print("Explanation :", res["explanation"])
        print("Chance      :", res["chance"])
        print("SIGNAL      :", res["signal"])
        print("Duration    :", res["duration"])
        print("──────────────────────────────")
        
        # Log the result
        log_analysis_result(res, path, user_prompt)
        
        # Display performance stats
        if PERFORMANCE_TRACKING:
            print("\n📈 Performance Statistics")
            print("──────────────────────────────")
            stats = perf_tracker.get_stats()
            for key, value in stats.items():
                print(f"{key.replace('_', ' ').title()}: {value}")
            print("──────────────────────────────")

        # click_button(res["signal"])
        
    except KeyboardInterrupt:
        print("\n⏹️  Stopping...")
    finally:
        # Stop monitoring
        if REAL_TIME_MONITORING:
            real_time_monitor.stop_monitoring()
        
        # Final performance report
        if PERFORMANCE_TRACKING:
            print("\n📊 Final Performance Report")
            print("=" * 50)
            final_stats = perf_tracker.get_stats()
            for key, value in final_stats.items():
                print(f"{key.replace('_', ' ').title()}: {value}")
        
        print("\n👋 Enhanced Auto Trader stopped.")
