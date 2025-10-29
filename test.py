"""
Test OCR Data Extraction from Trade Panel + Chart Functions
Tests the OCR regions and chart selector/dragger functions
"""

import pyautogui
import pytesseract
from PIL import Image, ImageOps
import time
import random

# Configuration
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Your updated coordinates
TRADE_PANEL = {
    'left': 2147,
    'top': 1071,
    'right': 2513,
    'bottom': 1168
}

# Chart selector coordinates
CHART_SELECTOR = {
    'plus_button': {
        'x': 218,
        'y': 167
    },
    'charts': [
        [440, 632],  # Chart option 1
        [442, 733],  # Chart option 2
        [448, 826],  # Chart option 3
        [454, 922],  # Chart option 4
        [445, 1011]   # Chart option 5
    ]
}

# Chart dragger coordinates
CHART_DRAGGER = {
    'start_x': 396,
    'end_x': 1180,
    'y': 778,
    'duration': 0.7
}

# Timing parameters
TIMING = {
    'chart_selector_delay': 0.5,
    'chart_dragger_delay': 0.3
}

OCR_REGIONS = {
    'currency': {
        'x_ratio': 0.28,
        'y_ratio': 0.05,
        'width_ratio': 0.32,  # 0.60 - 0.28
        'height_ratio': 0.45  # 0.50 - 0.05
    },
    'invested': {
        'x_ratio': 0.22,
        'y_ratio': 0.50,
        'width_ratio': 0.39,  # 0.61 - 0.22
        'height_ratio': 0.45  # 0.95 - 0.50
    },
    'duration': {
        'x_ratio': 0.65,
        'y_ratio': 0.05,
        'width_ratio': 0.34,  # 0.99 - 0.65
        'height_ratio': 0.45  # 0.50 - 0.05
    },
    'result': {
        'x_ratio': 0.61,
        'y_ratio': 0.50,
        'width_ratio': 0.38,  # 0.99 - 0.61
        'height_ratio': 0.45  # 0.95 - 0.50
    }
}

def preprocess_gray(image: Image.Image) -> Image.Image:
    """Convert to grayscale and apply slight contrast boost."""
    return ImageOps.autocontrast(image.convert("L"))

def ocr_clean(image: Image.Image, whitelist="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ:/₹.+-, ") -> str:
    """Extract text from image using OCR with whitelist."""
    config = f'--psm 7 -c tessedit_char_whitelist="{whitelist}"'
    text = pytesseract.image_to_string(image, config=config).strip()
    return text

def test_ocr_extraction():
    """Test OCR extraction from trade panel"""
    
    print("🔍 OCR Trade Panel Test")
    print("=" * 50)
    print("📍 Trade Panel Coordinates:")
    print(f"   Left: {TRADE_PANEL['left']}")
    print(f"   Top: {TRADE_PANEL['top']}")
    print(f"   Right: {TRADE_PANEL['right']}")
    print(f"   Bottom: {TRADE_PANEL['bottom']}")
    print(f"   Size: {TRADE_PANEL['right'] - TRADE_PANEL['left']}×{TRADE_PANEL['bottom'] - TRADE_PANEL['top']} pixels")
    
    print("\n⏳ Waiting 5 seconds for you to position the trade panel...")
    print("   Make sure the trade result panel is visible on screen!")
    
    for i in range(5, 0, -1):
        print(f"   {i}...")
        time.sleep(1)
    
    print("\n📸 Capturing trade panel...")
    
    # Capture the trade panel
    left, top, right, bottom = TRADE_PANEL['left'], TRADE_PANEL['top'], TRADE_PANEL['right'], TRADE_PANEL['bottom']
    img = pyautogui.screenshot(region=(left, top, right - left, bottom - top))
    
    # Save the full panel image
    img.save("test_trade_panel.png")
    print(f"✅ Saved full panel: test_trade_panel.png")
    
    w, h = img.size
    print(f"📏 Panel size: {w}×{h} pixels")
    
    print("\n🔍 Extracting OCR regions...")
    print("-" * 40)
    
    # Extract each region
    results = {}
    
    for region_name, region_config in OCR_REGIONS.items():
        print(f"\n📊 {region_name.upper()} Region:")
        
        # Calculate absolute coordinates from ratios
        x_start = int(w * region_config['x_ratio'])
        y_start = int(h * region_config['y_ratio'])
        x_end = int(w * (region_config['x_ratio'] + region_config['width_ratio']))
        y_end = int(h * (region_config['y_ratio'] + region_config['height_ratio']))
        
        print(f"   📍 Coordinates: ({x_start}, {y_start}) to ({x_end}, {y_end})")
        print(f"   📏 Size: {x_end - x_start}×{y_end - y_start} pixels")
        
        # Crop the region
        roi = (x_start, y_start, x_end, y_end)
        crop = img.crop(roi)
        
        # Save individual region
        crop_filename = f"test_{region_name}_region.png"
        crop.save(crop_filename)
        print(f"   💾 Saved: {crop_filename}")
        
        # Process with OCR
        gray = preprocess_gray(crop)
        
        # Different whitelists for different regions
        if region_name == 'currency':
            whitelist = "ABCDEFGHIJKLMNOPQRSTUVWXYZ/"
        elif region_name == 'duration':
            whitelist = "0123456789:"
        elif region_name == 'invested':
            whitelist = "0123456789₹"
        elif region_name == 'result':
            whitelist = "0123456789₹.+-"
        else:
            whitelist = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ:/₹.+-, "
        
        raw_text = ocr_clean(gray, whitelist)
        results[region_name] = raw_text
        
        print(f"   🔤 Raw OCR: '{raw_text}'")
        
        # Clean up the text based on region type
        if region_name == 'currency':
            import re
            currency_match = re.search(r'[A-Z]{3}/[A-Z]{3}', raw_text)
            clean_text = currency_match.group(0) if currency_match else raw_text
        elif region_name == 'duration':
            import re
            duration_match = re.search(r'\d{2}:\d{2}:\d{2}', raw_text) or re.search(r'\d{2}:\d{2}', raw_text)
            clean_text = duration_match.group(0) if duration_match else raw_text
        elif region_name == 'invested':
            import re
            clean_text = re.sub(r'[₹$€,]', '', raw_text)
            clean_text = re.sub(r'[^\d]', '', clean_text)
            if clean_text:
                clean_text = f"{clean_text} ₹"
            else:
                clean_text = "N/A"
        elif region_name == 'result':
            import re
            clean_text = re.sub(r'[₹$€,]', '', raw_text)
            numbers = re.findall(r'\d+', clean_text)
            if len(numbers) >= 2:
                whole = "".join(numbers[:-1])
                decimal = numbers[-1][:2]
                clean_text = f"{whole}.{decimal} ₹"
            elif len(numbers) == 1:
                clean_text = f"{numbers[0]} ₹"
            else:
                clean_text = "N/A"
        else:
            clean_text = raw_text
        
        print(f"   ✨ Clean Text: '{clean_text}'")
        results[f"{region_name}_clean"] = clean_text
    
    print("\n" + "=" * 50)
    print("📊 FINAL EXTRACTION RESULTS:")
    print("=" * 50)
    
    print(f"💱 Currency Pair: {results.get('currency_clean', 'N/A')}")
    print(f"💰 Invested Amount: {results.get('invested_clean', 'N/A')}")
    print(f"⏱️ Duration: {results.get('duration_clean', 'N/A')}")
    print(f"💵 Profit/Loss: {results.get('result_clean', 'N/A')}")
    
    print("\n🔍 Raw OCR Results:")
    for region in ['currency', 'invested', 'duration', 'result']:
        print(f"   {region}: '{results.get(region, 'N/A')}'")
    
    print("\n📁 Files Created:")
    print("   • test_trade_panel.png (full panel)")
    print("   • test_currency_region.png")
    print("   • test_invested_region.png") 
    print("   • test_duration_region.png")
    print("   • test_result_region.png")
    
    return results

def test_region_visualization():
    """Create a visual representation of the OCR regions"""
    print("\n🎨 Creating OCR Region Visualization...")
    
    # Create a test image with the panel dimensions
    panel_width = TRADE_PANEL['right'] - TRADE_PANEL['left']
    panel_height = TRADE_PANEL['bottom'] - TRADE_PANEL['top']
    
    from PIL import Image, ImageDraw, ImageFont
    
    # Create blank image
    img = Image.new('RGB', (panel_width, panel_height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Colors for each region
    colors = {
        'currency': 'lightblue',
        'invested': 'lightgreen', 
        'duration': 'lightyellow',
        'result': 'lightcoral'
    }
    
    # Draw each region
    for region_name, region_config in OCR_REGIONS.items():
        x_start = int(panel_width * region_config['x_ratio'])
        y_start = int(panel_height * region_config['y_ratio'])
        x_end = int(panel_width * (region_config['x_ratio'] + region_config['width_ratio']))
        y_end = int(panel_height * (region_config['y_ratio'] + region_config['height_ratio']))
        
        # Draw rectangle
        draw.rectangle([x_start, y_start, x_end, y_end], 
                      fill=colors[region_name], 
                      outline='black', 
                      width=2)
        
        # Add label
        label_x = x_start + 5
        label_y = y_start + 5
        draw.text((label_x, label_y), region_name.upper(), fill='black')
    
    # Save visualization
    img.save("ocr_regions_layout.png")
    print("✅ Saved OCR regions layout: ocr_regions_layout.png")

def test_chart_selector(delay=None):
    """Test the chart selector function"""
    if delay is None:
        delay = TIMING['chart_selector_delay']
    
    print("\n📈 CHART SELECTOR TEST")
    print("=" * 40)
    print("📍 Plus Button Coordinates:")
    print(f"   x: {CHART_SELECTOR['plus_button']['x']}")
    print(f"   y: {CHART_SELECTOR['plus_button']['y']}")
    
    print("\n📊 Available Chart Options:")
    for i, (x, y) in enumerate(CHART_SELECTOR['charts']):
        print(f"   Chart {i+1}: ({x}, {y})")
    
    print(f"\n⏳ Waiting 5 seconds before clicking...")
    print("   Make sure the chart selector area is visible!")
    
    for i in range(5, 0, -1):
        print(f"   {i}...")
        time.sleep(1)
    
    print("\n🖱️ Testing chart selector...")
    
    # Get coordinates
    plusx, plusy = CHART_SELECTOR['plus_button']['x'], CHART_SELECTOR['plus_button']['y']
    charts = CHART_SELECTOR['charts']
    
    print(f"🔘 Clicking plus button at ({plusx}, {plusy})")
    pyautogui.click(plusx, plusy)
    time.sleep(delay)
    
    # Select chart 5 specifically (index 4)
    chart_index = 4  
    # Chart 5 (0-indexed)
    chart_x, chart_y = charts[chart_index]
    
    print(f"🎯 Selecting chart {chart_index + 1} at ({chart_x}, {chart_y})")
    pyautogui.click(chart_x, chart_y)
    time.sleep(delay)
    
    print(f"✅ Chart selector test completed!")
    print(f"   Selected chart index: {chart_index + 1}")
    print(f"   Selected coordinates: ({chart_x}, {chart_y})")
    
    return chart_index, (chart_x, chart_y)

def test_chart_dragger(delay=None):
    """Test the chart dragger function"""
    if delay is None:
        delay = TIMING['chart_dragger_delay']
    
    print("\n🎯 CHART DRAGGER TEST")
    print("=" * 40)
    print("📍 Drag Coordinates:")
    print(f"   Start x: {CHART_DRAGGER['start_x']}")
    print(f"   End x: {CHART_DRAGGER['end_x']}")
    print(f"   Y position: {CHART_DRAGGER['y']}")
    print(f"   Duration: {CHART_DRAGGER['duration']} seconds")
    
    print(f"\n⏳ Waiting 5 seconds before dragging...")
    print("   Make sure the chart is visible and ready to drag!")
    
    for i in range(5, 0, -1):
        print(f"   {i}...")
        time.sleep(1)
    
    print("\n🖱️ Testing chart dragger...")
    
    # Get coordinates
    x1, x2, y = CHART_DRAGGER['start_x'], CHART_DRAGGER['end_x'], CHART_DRAGGER['y']
    duration = CHART_DRAGGER['duration']
    
    print(f"🎯 Moving to start position ({x1}, {y})")
    pyautogui.moveTo(x1, y)
    
    print(f"🖱️ Double-clicking at ({x1}, {y})")
    pyautogui.doubleClick()
    time.sleep(delay)
    
    print(f"🔄 Dragging from ({x1}, {y}) to ({x2}, {y}) over {duration}s")
    pyautogui.dragTo(x2, y, duration=duration, button='left')
    
    print(f"✅ Chart dragger test completed!")
    print(f"   Dragged distance: {x2 - x1} pixels")
    
    return (x1, y), (x2, y)

def test_chart_functions():
    """Test both chart selector and dragger functions"""
    print("\n🧪 CHART FUNCTIONS TEST")
    print("=" * 50)
    
    # Test chart selector
    chart_index, chart_coords = test_chart_selector()
    
    print("\n" + "-" * 30)
    
    # Test chart dragger
    start_pos, end_pos = test_chart_dragger()
    
    print("\n📊 CHART FUNCTIONS TEST SUMMARY:")
    print("=" * 40)
    print(f"✅ Chart Selector: Selected chart {chart_index + 1} at {chart_coords}")
    print(f"✅ Chart Dragger: Dragged from {start_pos} to {end_pos}")
    
    return {
        'selector': {'index': chart_index, 'coords': chart_coords},
        'dragger': {'start': start_pos, 'end': end_pos}
    }

if __name__ == "__main__":
    print("🧪 COMPREHENSIVE TRADING FUNCTIONS TEST")
    print("=" * 70)
    
    print("\nSelect test to run:")
    print("1. OCR Trade Panel Test")
    print("2. Chart Functions Test (Selector + Dragger)")
    print("3. All Tests")
    
    choice = input("\nEnter choice (1/2/3): ").strip()
    
    if choice == "1":
        print("\n🔍 Running OCR Test Only...")
        test_region_visualization()
        results = test_ocr_extraction()
        print("\n🎯 OCR Test completed!")
        
    elif choice == "2":
        print("\n📈 Running Chart Functions Test Only...")
        chart_results = test_chart_functions()
        print("\n🎯 Chart Functions Test completed!")
        
    elif choice == "3":
        print("\n🔄 Running All Tests...")
        
        # OCR Test
        print("\n" + "="*50)
        print("PART 1: OCR REGIONS TEST")
        print("="*50)
        test_region_visualization()
        ocr_results = test_ocr_extraction()
        
        # Chart Functions Test
        print("\n" + "="*50)
        print("PART 2: CHART FUNCTIONS TEST")
        print("="*50)
        chart_results = test_chart_functions()
        
        print("\n🎉 ALL TESTS COMPLETED!")
        print("=" * 50)
        print("📁 Files created:")
        print("   • ocr_regions_layout.png")
        print("   • test_trade_panel.png")
        print("   • test_*_region.png files")
        
    else:
        print("❌ Invalid choice. Please run again and select 1, 2, or 3.")
    
    print("\n✅ Test session finished!")
