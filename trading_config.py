"""
Trading Configuration File
All coordinates, UI elements, and trading parameters in one place
"""

class TradingConfig:
    """Centralized configuration for all trading coordinates and parameters"""
    
    # =============================================================================
    # UI COORDINATES
    # =============================================================================
    
    # Price Input Field
    PRICE_INPUT = {
        'x': 2299,
        'y': 482
    }
    
    # Chart Selector
    CHART_SELECTOR = {
        'plus_button': {
            'x': 218,
            'y': 167
        },
        'charts': [
            [440, 632],  # Chart option 1
            [442, 733],  # Chart option 2
            [448, 826],  # Chart option 3
            [454, 922],   # Chart option 4
            [445, 1011]    # Chart option 5
        ]
    }
    
    # Chart Dragger
    CHART_DRAGGER = {
        'start_x': 396,
        'end_x': 1180,
        'y': 778,
        'duration': 0.7
    }
    
    # Trading Buttons
    TRADING_BUTTONS = {
        'up': {
            'x': 2336,
            'y': 596
        },
        'down': {
            'x': 2317,
            'y': 778
        }
    }
    
   
    # OHLC Data Capture Region
    OHLC_CAPTURE = {
        'left': 364,
        'top': 1350,
        'right': 550,
        'bottom': 1501
    }
    
    # =============================================================================
    # TRADING PARAMETERS
    # =============================================================================
    
    # Compound Trading Levels
    COMPOUND_PRICES = [100, 128, 230, 430, 788, 1444, 2645, 4846, 8879, 16265, 29797, 54587]
    
    # Timing Parameters
    TIMING = {
        'price_update_delay': 3,
        'chart_selector_delay': 0.5,
        'chart_dragger_delay': 0.3,
        'click_delay': 0.3,
        'hotkey_delay': 0.2,
        'paste_delay': 0.5,
        'wait_for_optimal_time': 60,  # seconds
        'minimum_candles': 40
    }
    
    # Default Trading Parameters
    DEFAULTS = {
        'confidence_threshold': 0.6,
        'adaptive_weights': {
            'gpt': 0.35,
            'indicators': 0.45,
            'rag': 0.20
        },
        'base_interval': 120,  # seconds
        'min_interval': 30,    # seconds
        'trading_hours': list(range(0, 24))  # 24/7 initially
    }
    
    # =============================================================================
    # OCR REGIONS (Relative to trade panel)
    # =============================================================================
     # Trade Panel (for OCR result capture)
    TRADE_PANEL = {
        'left': 2147,
        'top': 1071,
        'right': 2513,
        'bottom': 1168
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
    
    # =============================================================================
    # MARKET ANALYSIS PARAMETERS
    # =============================================================================
    
    MARKET_ANALYSIS = {
        'volatility_thresholds': {
            'low': 0.3,
            'medium': 0.7,
            'high': 1.0
        },
        'trend_strength_thresholds': {
            'weak': 0.3,
            'medium': 0.6,
            'strong': 0.8
        },
        'confidence_levels': {
            'low': 0.5,
            'medium': 0.7,
            'high': 0.85
        }
    }
    
    # =============================================================================
    # FILE PATHS
    # =============================================================================
    
    # Data storage configuration
    DATA_DIR = 'data'
    TRADE_HISTORY_DIR = f'{DATA_DIR}/trade_history'
    LOGS_DIR = f'{DATA_DIR}/logs'
    BACKUPS_DIR = f'{DATA_DIR}/backups'
    
    FILE_PATHS = {
        'data_dir': DATA_DIR,
        'trade_snapshots': f'{TRADE_HISTORY_DIR}/enhanced_trade_snapshots.csv',
        'ohlc_dump': f'{TRADE_HISTORY_DIR}/enhanced_ohlc_dump.csv',
        'trading_log': f'{LOGS_DIR}/trading.log',
        'temporal_weights': f'{DATA_DIR}/temporal_weights.json',
        'trade_images': 'traderesult/images/',
        'tesseract_path': r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    }

    # =============================================================================
    # API KEYS
    # =============================================================================
    API_KEYS = {
        'openai': 'YOUR_OPENAI_API_KEY'
    }
    
    # =============================================================================
    # HELPER METHODS
    # =============================================================================
    
    @classmethod
    def get_price_input_coords(cls):
        """Get price input field coordinates"""
        return cls.PRICE_INPUT['x'], cls.PRICE_INPUT['y']
    
    @classmethod
    def get_chart_plus_coords(cls):
        """Get chart selector plus button coordinates"""
        return cls.CHART_SELECTOR['plus_button']['x'], cls.CHART_SELECTOR['plus_button']['y']
    
    @classmethod
    def get_chart_options(cls):
        """Get all chart option coordinates"""
        return cls.CHART_SELECTOR['charts']
    
    @classmethod
    def get_chart_dragger_coords(cls):
        """Get chart dragger coordinates"""
        return (cls.CHART_DRAGGER['start_x'], 
                cls.CHART_DRAGGER['end_x'], 
                cls.CHART_DRAGGER['y'])
    
    @classmethod
    def get_trading_button_coords(cls, action):
        """Get trading button coordinates for 'up' or 'down'"""
        if action in cls.TRADING_BUTTONS:
            return cls.TRADING_BUTTONS[action]['x'], cls.TRADING_BUTTONS[action]['y']
        return None
    
    @classmethod
    def get_trade_panel_coords(cls):
        """Get trade panel coordinates as tuple (left, top, right, bottom)"""
        return (cls.TRADE_PANEL['left'], 
                cls.TRADE_PANEL['top'], 
                cls.TRADE_PANEL['right'], 
                cls.TRADE_PANEL['bottom'])
    
    @classmethod
    def get_ohlc_capture_coords(cls):
        """Get OHLC capture region coordinates"""
        return (cls.OHLC_CAPTURE['left'], 
                cls.OHLC_CAPTURE['top'], 
                cls.OHLC_CAPTURE['right'], 
                cls.OHLC_CAPTURE['bottom'])
    
    @classmethod
    def update_coordinate(cls, section, key, x=None, y=None):
        """Update a coordinate dynamically"""
        if hasattr(cls, section.upper()):
            config_section = getattr(cls, section.upper())
            if key in config_section:
                if x is not None:
                    config_section[key]['x'] = x
                if y is not None:
                    config_section[key]['y'] = y
                print(f"✅ Updated {section}.{key}: x={x}, y={y}")
            else:
                print(f"❌ Key '{key}' not found in {section}")
        else:
            print(f"❌ Section '{section}' not found")
    
    @classmethod
    def save_config_to_file(cls, filename='trading_config_backup.json'):
        """Save current configuration to JSON file"""
        import json
        config_dict = {
            'PRICE_INPUT': cls.PRICE_INPUT,
            'CHART_SELECTOR': cls.CHART_SELECTOR,
            'CHART_DRAGGER': cls.CHART_DRAGGER,
            'TRADING_BUTTONS': cls.TRADING_BUTTONS,
            'TRADE_PANEL': cls.TRADE_PANEL,
            'OHLC_CAPTURE': cls.OHLC_CAPTURE,
            'COMPOUND_PRICES': cls.COMPOUND_PRICES,
            'TIMING': cls.TIMING,
            'DEFAULTS': cls.DEFAULTS
        }
        
        with open(filename, 'w') as f:
            json.dump(config_dict, f, indent=4)
        print(f"✅ Configuration saved to {filename}")
    
    @classmethod
    def load_config_from_file(cls, filename='trading_config_backup.json'):
        """Load configuration from JSON file"""
        import json
        try:
            with open(filename, 'r') as f:
                config_dict = json.load(f)
            
            # Update class attributes
            for key, value in config_dict.items():
                if hasattr(cls, key):
                    setattr(cls, key, value)
            
            print(f"✅ Configuration loaded from {filename}")
            return True
        except FileNotFoundError:
            print(f"❌ Configuration file {filename} not found")
            return False
        except Exception as e:
            print(f"❌ Error loading configuration: {e}")
            return False


# =============================================================================
# USAGE EXAMPLES
# =============================================================================

if __name__ == "__main__":
    # Example usage
    config = TradingConfig()
    
    print("📊 Trading Configuration Loaded")
    print("=" * 50)
    
    print(f"💰 Price Input: {config.get_price_input_coords()}")
    print(f"📈 Chart Plus Button: {config.get_chart_plus_coords()}")
    print(f"🎯 Trading Buttons - UP: {config.get_trading_button_coords('up')}")
    print(f"🎯 Trading Buttons - DOWN: {config.get_trading_button_coords('down')}")
    print(f"📊 Trade Panel: {config.get_trade_panel_coords()}")
    print(f"📈 OHLC Capture: {config.get_ohlc_capture_coords()}")
    
    print(f"\n💵 Compound Prices: {config.COMPOUND_PRICES[:5]}...")
    print(f"⏰ Default Timing: {config.TIMING}")
    
    # Save configuration
    config.save_config_to_file()
