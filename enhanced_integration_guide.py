"""
Enhanced Integration Guide for Temporal Adaptive Trading
How to integrate the new reporting and temporal features into autotrade_m_enhanced.py
"""

# INTEGRATION STEPS FOR AUTOTRADE_M_ENHANCED.PY

"""
1. ADD IMPORTS AT THE TOP:
"""
from trading_performance_reporter import TradingPerformanceReporter
from temporal_adaptive_trader import TemporalAdaptiveTrader

"""
2. MODIFY EnhancedAutoTrader.__init__() METHOD:
"""
def __init__(self):
    # Existing code...
    self.data_analyzer = TradingDataAnalyzer()
    self.trading_history = []
    
    # ADD THESE NEW COMPONENTS:
    self.performance_reporter = TradingPerformanceReporter()
    self.temporal_trader = TemporalAdaptiveTrader()
    
    # Replace static adaptive_weights with temporal ones
    current_weights, weight_source = self.temporal_trader.get_adaptive_weights()
    self.adaptive_weights = current_weights
    print(f"🕐 Using temporal weights from: {weight_source}")
    
    # Existing code continues...

"""
3. MODIFY should_trade_now() METHOD:
"""
def should_trade_now(self):
    """Enhanced trading time decision with temporal analysis"""
    # Use temporal trader's enhanced logic
    should_trade, metrics = self.temporal_trader.should_trade_now()
    
    if should_trade:
        # Update weights based on current time
        current_weights, weight_source = self.temporal_trader.get_adaptive_weights()
        self.adaptive_weights = current_weights
        print(f"🕐 Updated weights from: {weight_source}")
        print(f"⚖️ Current weights: GPT={current_weights['gpt']:.3f}, "
              f"Indicators={current_weights['indicators']:.3f}, RAG={current_weights['rag']:.3f}")
    
    return should_trade

"""
4. ADD NEW METHOD FOR GENERATING REPORTS:
"""
def generate_performance_reports(self):
    """Generate comprehensive performance reports"""
    print("\n📊 Generating Performance Reports...")
    
    # System performance report
    self.performance_reporter.run_complete_analysis()
    
    # Temporal analysis
    self.temporal_trader.print_temporal_analysis()
    
    print("✅ Reports generated successfully!")

"""
5. MODIFY compound_trade_manager() METHOD:
"""
def compound_trade_manager(self):
    """Enhanced compound trade manager with temporal adaptation"""
    from demo import TradingAnalyzer
    
    prices = [100, 128, 230, 430, 788, 1444, 2645, 4846, 8879, 16265, 29797, 54587]
    i = 0
    trade_count = 0
    
    print("🚀 Starting Enhanced Temporal Compound Trading Manager...")
    
    # Initial temporal analysis
    self.temporal_trader.print_temporal_analysis()
    
    while True:
        trade_count += 1
        
        # Enhanced time-based trading decision
        if not self.should_trade_now():
            current_time = datetime.now()
            print(f"⏰ Waiting for optimal trading time... Current: {current_time.strftime('%A %H:%M')}")
            time.sleep(300)  # Wait 5 minutes
            continue
        
        # Update temporal weights for current time
        current_weights, weight_source = self.temporal_trader.get_adaptive_weights()
        self.adaptive_weights = current_weights
        
        # Existing trading logic...
        analyzer = TradingAnalyzer()
        self.update_price(2310, 422, prices[i])
        time.sleep(3)
        self.chart_selector()
        time.sleep(3)
        self.chart_dragger()
        time.sleep(3)
        
        ohlc_data = analyzer.run()
        if len(ohlc_data) < 40:
            print("Not enough candles data so skipping this round.")
            continue
        
        compound, trend = self.save_snapshot(ohlc_data)
        
        if compound and trend != "uncertain":
            i += 1
            print(f"🎯 Compound level {i} achieved!")
        else:
            i = 0
            print("🔄 Resetting to compound level 0")
        
        if i == 11:
            print("🎉 Compound Trading Successful!")
            break
        
        # Generate reports every 20 trades
        if trade_count % 20 == 0:
            print(f"\n📊 Generating periodic reports (Trade #{trade_count})...")
            self.generate_performance_reports()
            
            # Save updated temporal weights
            self.temporal_trader.save_temporal_weights()

"""
6. ADD NEW COMMAND LINE OPTIONS TO main():
"""
def main():
    """Enhanced main function with reporting options"""
    import sys
    
    print("🚀 Enhanced Auto Trader Starting...")
    print("=" * 60)
    
    trader = EnhancedAutoTrader()
    
    # Check for command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "--report":
            print("\n📊 Generating Performance Reports Only...")
            trader.generate_performance_reports()
            return
        elif sys.argv[1] == "--temporal":
            print("\n🕐 Temporal Analysis Only...")
            trader.temporal_trader.print_temporal_analysis()
            return
        elif sys.argv[1] == "--help":
            print("\n📖 Available Options:")
            print("   python autotrade_m_enhanced.py           # Run trading")
            print("   python autotrade_m_enhanced.py --report  # Generate reports only")
            print("   python autotrade_m_enhanced.py --temporal # Temporal analysis only")
            return
    
    # Run data analysis first
    print("\n📊 Running historical data analysis...")
    trader.data_analyzer.run_complete_analysis()
    
    # Start trading
    print("\n🎯 Starting enhanced compound trading...")
    time.sleep(5)
    trader.compound_trade_manager()

"""
7. ADDITIONAL UTILITY METHODS TO ADD:
"""
def get_current_system_performance(self):
    """Get real-time performance metrics"""
    return self.performance_reporter._get_system_metrics()

def get_temporal_insights(self):
    """Get current temporal trading insights"""
    return self.temporal_trader.get_temporal_insights()

def update_temporal_weights_from_recent_trades(self):
    """Update temporal weights based on recent trading performance"""
    # Reload data to include latest trades
    self.temporal_trader.load_and_analyze_temporal_data()
    
    # Update current weights
    current_weights, weight_source = self.temporal_trader.get_adaptive_weights()
    self.adaptive_weights = current_weights
    
    print(f"🔄 Updated temporal weights from recent trades")
    print(f"📊 Source: {weight_source}")

"""
USAGE EXAMPLES:

1. Run trading with temporal adaptation:
   python autotrade_m_enhanced.py

2. Generate performance reports only:
   python autotrade_m_enhanced.py --report

3. View temporal analysis only:
   python autotrade_m_enhanced.py --temporal

4. Generate reports from Python:
   from trading_performance_reporter import TradingPerformanceReporter
   reporter = TradingPerformanceReporter()
   reporter.run_complete_analysis()

5. Check current temporal weights:
   from temporal_adaptive_trader import TemporalAdaptiveTrader
   trader = TemporalAdaptiveTrader()
   weights, source = trader.get_adaptive_weights()
   print(f"Current weights: {weights}")
"""
