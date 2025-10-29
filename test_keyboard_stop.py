"""
Test Keyboard Stop Functionality
Tests the 'q' key stopping mechanism and OHLC capture
"""

import pyautogui
import time
import keyboard
import threading
from PIL import Image
import pytesseract

# Configuration
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# OHLC capture region from your config
OHLC_CAPTURE = {
    'left': 364,
    'top': 1350,
    'right': 550,
    'bottom': 1501
}

class KeyboardStopTest:
    def __init__(self):
        self.stop_flag = False
        self.captured_candles = []
        self.unique_candles = set()
    
    def keyboard_listener(self):
        """Listen for 'q' key press to stop the process"""
        print("🎹 Keyboard listener started - Press 'q' to stop")
        
        while not self.stop_flag:
            try:
                if keyboard.is_pressed('q'):
                    print("\n🛑 'Q' key detected! Stopping...")
                    self.stop_flag = True
                    break
                time.sleep(0.1)  # Check every 100ms
            except Exception as e:
                print(f"❌ Keyboard listener error: {e}")
                break
    
    def alternative_keyboard_listener(self):
        """Alternative method using keyboard.wait"""
        print("🎹 Alternative keyboard listener - Press 'q' to stop")
        
        def on_q_press():
            print("\n🛑 'Q' key detected! Stopping...")
            self.stop_flag = True
        
        keyboard.add_hotkey('q', on_q_press)
        
        while not self.stop_flag:
            time.sleep(0.1)
    
    def capture_ohlc_data(self):
        """Capture OHLC data from screen region"""
        try:
            # Capture the OHLC region
            left, top, right, bottom = (OHLC_CAPTURE['left'], OHLC_CAPTURE['top'], 
                                       OHLC_CAPTURE['right'], OHLC_CAPTURE['bottom'])
            
            img = pyautogui.screenshot(region=(left, top, right - left, bottom - top))
            
            # Save for debugging
            img.save("test_ohlc_capture.png")
            
            # Convert to grayscale and extract text
            gray_img = img.convert('L')
            
            # OCR configuration for numbers
            config = '--psm 6 -c tessedit_char_whitelist=0123456789.'
            text = pytesseract.image_to_string(gray_img, config=config)
            
            # Extract potential OHLC values
            import re
            numbers = re.findall(r'\d+\.\d+', text)
            
            if numbers:
                # Try to parse as OHLC (assuming 4 numbers per candle)
                if len(numbers) >= 4:
                    for i in range(0, len(numbers) - 3, 4):
                        try:
                            ohlc = {
                                'open': float(numbers[i]),
                                'high': float(numbers[i + 1]),
                                'low': float(numbers[i + 2]),
                                'close': float(numbers[i + 3])
                            }
                            
                            # Create unique key
                            candle_key = f"{ohlc['open']}-{ohlc['high']}-{ohlc['low']}-{ohlc['close']}"
                            
                            if candle_key not in self.unique_candles:
                                self.unique_candles.add(candle_key)
                                self.captured_candles.append(ohlc)
                                
                        except ValueError:
                            continue
            
            return len(numbers)
            
        except Exception as e:
            print(f"❌ OHLC capture error: {e}")
            return 0
    
    def test_keyboard_stop_method1(self):
        """Test Method 1: keyboard.is_pressed() in loop"""
        print("\n🧪 TEST METHOD 1: keyboard.is_pressed()")
        print("=" * 50)
        
        self.stop_flag = False
        self.captured_candles = []
        self.unique_candles = set()
        
        # Start keyboard listener in separate thread
        keyboard_thread = threading.Thread(target=self.keyboard_listener)
        keyboard_thread.daemon = True
        keyboard_thread.start()
        
        print("⏳ Starting OHLC capture in 3 seconds...")
        print("   Make sure your chart is visible!")
        
        for i in range(3, 0, -1):
            print(f"   {i}...")
            time.sleep(1)
        
        print("🟢 Monitoring... Press 'q' to stop.")
        
        capture_count = 0
        start_time = time.time()
        
        while not self.stop_flag:
            numbers_found = self.capture_ohlc_data()
            capture_count += 1
            
            if capture_count % 10 == 0:  # Update every 10 captures
                elapsed = time.time() - start_time
                print(f"📊 Captures: {capture_count}, Unique candles: {len(self.unique_candles)}, "
                      f"Time: {elapsed:.1f}s, Numbers found: {numbers_found}")
            
            time.sleep(0.01)  # 10ms interval
            
            # Safety timeout
            if time.time() - start_time > 30:
                print("⏰ 30-second timeout reached")
                break
        
        print(f"\n🛑 Stopped. Total unique candles captured: {len(self.unique_candles)}")
        return len(self.unique_candles)
    
    def test_keyboard_stop_method2(self):
        """Test Method 2: keyboard.add_hotkey()"""
        print("\n🧪 TEST METHOD 2: keyboard.add_hotkey()")
        print("=" * 50)
        
        self.stop_flag = False
        self.captured_candles = []
        self.unique_candles = set()
        
        # Set up hotkey
        def stop_capture():
            print("\n🛑 Hotkey 'q' detected! Stopping...")
            self.stop_flag = True
        
        keyboard.add_hotkey('q', stop_capture)
        
        print("⏳ Starting OHLC capture in 3 seconds...")
        print("   Make sure your chart is visible!")
        
        for i in range(3, 0, -1):
            print(f"   {i}...")
            time.sleep(1)
        
        print("🟢 Monitoring... Press 'q' to stop.")
        
        capture_count = 0
        start_time = time.time()
        
        while not self.stop_flag:
            numbers_found = self.capture_ohlc_data()
            capture_count += 1
            
            if capture_count % 10 == 0:
                elapsed = time.time() - start_time
                print(f"📊 Captures: {capture_count}, Unique candles: {len(self.unique_candles)}, "
                      f"Time: {elapsed:.1f}s, Numbers found: {numbers_found}")
            
            time.sleep(0.01)
            
            # Safety timeout
            if time.time() - start_time > 30:
                print("⏰ 30-second timeout reached")
                break
        
        # Clean up hotkey
        keyboard.remove_hotkey('q')
        
        print(f"\n🛑 Stopped. Total unique candles captured: {len(self.unique_candles)}")
        return len(self.unique_candles)
    
    def test_keyboard_stop_method3(self):
        """Test Method 3: Simple input() method"""
        print("\n🧪 TEST METHOD 3: input() method")
        print("=" * 50)
        
        self.stop_flag = False
        self.captured_candles = []
        self.unique_candles = set()
        
        print("⏳ Starting OHLC capture...")
        print("   Type 'q' and press Enter to stop, or just press Ctrl+C")
        
        def capture_loop():
            capture_count = 0
            start_time = time.time()
            
            while not self.stop_flag:
                numbers_found = self.capture_ohlc_data()
                capture_count += 1
                
                if capture_count % 10 == 0:
                    elapsed = time.time() - start_time
                    print(f"📊 Captures: {capture_count}, Unique candles: {len(self.unique_candles)}, "
                          f"Time: {elapsed:.1f}s, Numbers found: {numbers_found}")
                
                time.sleep(0.01)
                
                if time.time() - start_time > 30:
                    print("⏰ 30-second timeout reached")
                    break
        
        # Start capture in separate thread
        capture_thread = threading.Thread(target=capture_loop)
        capture_thread.daemon = True
        capture_thread.start()
        
        try:
            user_input = input("🟢 Monitoring... Type 'q' and press Enter to stop: ")
            if user_input.lower() == 'q':
                self.stop_flag = True
        except KeyboardInterrupt:
            print("\n🛑 Ctrl+C detected! Stopping...")
            self.stop_flag = True
        
        # Wait for capture thread to finish
        capture_thread.join(timeout=1)
        
        print(f"\n🛑 Stopped. Total unique candles captured: {len(self.unique_candles)}")
        return len(self.unique_candles)
    
    def test_ohlc_region_only(self):
        """Test just the OHLC capture region"""
        print("\n🧪 TEST: OHLC REGION CAPTURE")
        print("=" * 50)
        
        print(f"📍 OHLC Capture Region:")
        print(f"   Left: {OHLC_CAPTURE['left']}")
        print(f"   Top: {OHLC_CAPTURE['top']}")
        print(f"   Right: {OHLC_CAPTURE['right']}")
        print(f"   Bottom: {OHLC_CAPTURE['bottom']}")
        print(f"   Size: {OHLC_CAPTURE['right'] - OHLC_CAPTURE['left']}×{OHLC_CAPTURE['bottom'] - OHLC_CAPTURE['top']} pixels")
        
        print("\n⏳ Waiting 5 seconds for you to position chart...")
        for i in range(5, 0, -1):
            print(f"   {i}...")
            time.sleep(1)
        
        print("\n📸 Capturing OHLC region...")
        
        # Single capture test
        numbers_found = self.capture_ohlc_data()
        
        print(f"✅ Capture completed!")
        print(f"   Numbers found: {numbers_found}")
        print(f"   Unique candles: {len(self.unique_candles)}")
        print(f"   Saved: test_ohlc_capture.png")
        
        if self.captured_candles:
            print("\n📊 Sample candles:")
            for i, candle in enumerate(self.captured_candles[:3]):
                print(f"   Candle {i+1}: O={candle['open']}, H={candle['high']}, L={candle['low']}, C={candle['close']}")
        
        return numbers_found

def main():
    tester = KeyboardStopTest()
    
    print("🧪 KEYBOARD STOP & OHLC CAPTURE TEST")
    print("=" * 60)
    
    print("\nSelect test to run:")
    print("1. Test keyboard.is_pressed() method")
    print("2. Test keyboard.add_hotkey() method") 
    print("3. Test input() method")
    print("4. Test OHLC region capture only")
    print("5. Run all tests")
    
    choice = input("\nEnter choice (1/2/3/4/5): ").strip()
    
    results = {}
    
    if choice == "1":
        results['method1'] = tester.test_keyboard_stop_method1()
        
    elif choice == "2":
        results['method2'] = tester.test_keyboard_stop_method2()
        
    elif choice == "3":
        results['method3'] = tester.test_keyboard_stop_method3()
        
    elif choice == "4":
        results['ohlc_only'] = tester.test_ohlc_region_only()
        
    elif choice == "5":
        print("\n🔄 Running all tests...")
        
        results['ohlc_only'] = tester.test_ohlc_region_only()
        results['method1'] = tester.test_keyboard_stop_method1()
        results['method2'] = tester.test_keyboard_stop_method2()
        results['method3'] = tester.test_keyboard_stop_method3()
        
        print("\n🎉 ALL TESTS COMPLETED!")
        print("=" * 50)
        for test_name, candle_count in results.items():
            print(f"   {test_name}: {candle_count} candles captured")
    
    else:
        print("❌ Invalid choice")
        return
    
    print("\n✅ Test session finished!")
    print("📁 Files created: test_ohlc_capture.png")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test error: {e}")
        import traceback
        traceback.print_exc()
