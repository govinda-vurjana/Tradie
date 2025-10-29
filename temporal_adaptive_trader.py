"""
Temporal Adaptive Trading System
Enhanced autotrade_m_enhanced.py with day/time-based adaptive weights and clustering
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import warnings
warnings.filterwarnings('ignore')

class TemporalAdaptiveTrader:
    def __init__(self, csv_path="enhanced_trade_snapshots.csv"):
        self.csv_path = csv_path
        self.data = None
        
        # Base adaptive weights
        self.base_weights = {
            'gpt': 0.35,
            'indicators': 0.45, 
            'rag': 0.20
        }
        
        # Temporal adaptive weights storage
        self.temporal_weights = {
            'hourly': {},  # weights by hour
            'daily': {},   # weights by day of week
            'combined': {} # weights by hour+day combination
        }
        
        # Performance tracking by time
        self.temporal_performance = {
            'hourly': {},
            'daily': {},
            'combined': {}
        }
        
        # Load historical data and calculate temporal weights
        self.load_and_analyze_temporal_data()
    
    def load_and_analyze_temporal_data(self):
        """Load data and analyze temporal patterns"""
        try:
            self.data = pd.read_csv(self.csv_path)
            print(f"✅ Loaded {len(self.data)} trading records for temporal analysis")
            
            # Prepare temporal features
            self.data['timestamp'] = pd.to_datetime(self.data['timestamp'], errors='coerce')
            self.data['hour'] = self.data['timestamp'].dt.hour
            self.data['day_of_week'] = self.data['timestamp'].dt.dayofweek
            self.data['day_name'] = self.data['timestamp'].dt.day_name()
            
            # Clean profit/loss data
            if 'trade_profit_loss' in self.data.columns:
                self.data['profit_loss_numeric'] = self.data['trade_profit_loss'].str.extract(r'([+-]?\d+\.?\d*)').astype(float)
                self.data['is_profitable'] = self.data['profit_loss_numeric'] > 0
            
            # Create signal accuracy columns
            self._create_signal_accuracy_columns()
            
            # Calculate temporal weights
            self._calculate_temporal_weights()
            
        except FileNotFoundError:
            print(f"⚠️ File {self.csv_path} not found. Using default weights.")
            self._initialize_default_weights()
        except Exception as e:
            print(f"❌ Error loading temporal data: {e}. Using default weights.")
            self._initialize_default_weights()
    
    def _create_signal_accuracy_columns(self):
        """Create accuracy columns for each signal source"""
        if 'final_action' not in self.data.columns or 'is_profitable' not in self.data.columns:
            return
        
        # GPT Signal Accuracy
        if 'gpt_signal' in self.data.columns:
            self.data['gpt_correct'] = (
                ((self.data['gpt_signal'] == 'BUY') & (self.data['final_action'] == 'up') & self.data['is_profitable']) |
                ((self.data['gpt_signal'] == 'SELL') & (self.data['final_action'] == 'down') & self.data['is_profitable'])
            )
        
        # Indicator Signal Accuracy
        if 'indicator_trend' in self.data.columns:
            self.data['indicator_correct'] = (
                ((self.data['indicator_trend'] == 'uptrend') & (self.data['final_action'] == 'up') & self.data['is_profitable']) |
                ((self.data['indicator_trend'] == 'downtrend') & (self.data['final_action'] == 'down') & self.data['is_profitable'])
            )
        
        # RAG Signal Accuracy
        if 'rag_prediction' in self.data.columns:
            self.data['rag_correct'] = (
                ((self.data['rag_prediction'] == 'uptrend') & (self.data['final_action'] == 'up') & self.data['is_profitable']) |
                ((self.data['rag_prediction'] == 'downtrend') & (self.data['final_action'] == 'down') & self.data['is_profitable'])
            )
    
    def _calculate_temporal_weights(self):
        """Calculate adaptive weights based on temporal performance"""
        print("🕐 Calculating temporal adaptive weights...")
        
        systems = [
            ('gpt', 'gpt_correct'),
            ('indicators', 'indicator_correct'),
            ('rag', 'rag_correct')
        ]
        
        # Calculate hourly weights
        for hour in range(24):
            hour_data = self.data[self.data['hour'] == hour]
            if len(hour_data) > 5:  # Minimum trades for statistical significance
                weights = self._calculate_weights_for_subset(hour_data, systems)
                self.temporal_weights['hourly'][hour] = weights
                
                # Store performance metrics
                self.temporal_performance['hourly'][hour] = {
                    'total_trades': len(hour_data),
                    'win_rate': (hour_data['is_profitable'].sum() / len(hour_data)) * 100 if len(hour_data) > 0 else 0,
                    'avg_profit': hour_data['profit_loss_numeric'].mean() if 'profit_loss_numeric' in hour_data.columns else 0
                }
        
        # Calculate daily weights
        for day in range(7):  # 0=Monday, 6=Sunday
            day_data = self.data[self.data['day_of_week'] == day]
            if len(day_data) > 5:
                weights = self._calculate_weights_for_subset(day_data, systems)
                self.temporal_weights['daily'][day] = weights
                
                # Store performance metrics
                day_name = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'][day]
                self.temporal_performance['daily'][day] = {
                    'day_name': day_name,
                    'total_trades': len(day_data),
                    'win_rate': (day_data['is_profitable'].sum() / len(day_data)) * 100 if len(day_data) > 0 else 0,
                    'avg_profit': day_data['profit_loss_numeric'].mean() if 'profit_loss_numeric' in day_data.columns else 0
                }
        
        # Calculate combined hour+day weights for high-frequency combinations
        for hour in range(24):
            for day in range(7):
                combined_data = self.data[(self.data['hour'] == hour) & (self.data['day_of_week'] == day)]
                if len(combined_data) > 3:  # Lower threshold for combined analysis
                    weights = self._calculate_weights_for_subset(combined_data, systems)
                    self.temporal_weights['combined'][f"{day}_{hour}"] = weights
                    
                    self.temporal_performance['combined'][f"{day}_{hour}"] = {
                        'total_trades': len(combined_data),
                        'win_rate': (combined_data['is_profitable'].sum() / len(combined_data)) * 100 if len(combined_data) > 0 else 0,
                        'avg_profit': combined_data['profit_loss_numeric'].mean() if 'profit_loss_numeric' in combined_data.columns else 0
                    }
        
        print(f"✅ Calculated temporal weights for:")
        print(f"   📅 {len(self.temporal_weights['hourly'])} hours")
        print(f"   🗓️ {len(self.temporal_weights['daily'])} days")
        print(f"   🕐📅 {len(self.temporal_weights['combined'])} hour+day combinations")
    
    def _calculate_weights_for_subset(self, data_subset, systems):
        """Calculate optimal weights for a data subset based on accuracy"""
        if len(data_subset) == 0:
            return self.base_weights.copy()
        
        system_accuracies = {}
        
        for system_name, correct_col in systems:
            if correct_col in data_subset.columns:
                # Calculate accuracy for this system in this time period
                system_trades = data_subset[data_subset[correct_col].notna()]
                if len(system_trades) > 0:
                    accuracy = system_trades[correct_col].mean()
                    system_accuracies[system_name] = accuracy
                else:
                    system_accuracies[system_name] = 0.5  # Default neutral accuracy
            else:
                system_accuracies[system_name] = 0.5
        
        # Convert accuracies to weights (higher accuracy = higher weight)
        total_accuracy = sum(system_accuracies.values())
        if total_accuracy > 0:
            weights = {system: (acc / total_accuracy) for system, acc in system_accuracies.items()}
        else:
            weights = self.base_weights.copy()
        
        # Ensure weights are within reasonable bounds (0.1 to 0.7)
        for system in weights:
            weights[system] = max(0.1, min(0.7, weights[system]))
        
        # Normalize to sum to 1.0
        total_weight = sum(weights.values())
        if total_weight > 0:
            weights = {system: weight / total_weight for system, weight in weights.items()}
        
        return weights
    
    def _initialize_default_weights(self):
        """Initialize default weights when no historical data is available"""
        print("⚠️ Initializing default temporal weights...")
        
        # Set default weights for all hours and days
        for hour in range(24):
            self.temporal_weights['hourly'][hour] = self.base_weights.copy()
        
        for day in range(7):
            self.temporal_weights['daily'][day] = self.base_weights.copy()
    
    def get_adaptive_weights(self, current_time=None):
        """Get adaptive weights based on current time"""
        if current_time is None:
            current_time = datetime.now()
        
        hour = current_time.hour
        day_of_week = current_time.weekday()  # 0=Monday, 6=Sunday
        
        # Priority: Combined > Hourly > Daily > Base
        combined_key = f"{day_of_week}_{hour}"
        
        if combined_key in self.temporal_weights['combined']:
            weights = self.temporal_weights['combined'][combined_key].copy()
            source = f"Combined (Day {day_of_week}, Hour {hour})"
        elif hour in self.temporal_weights['hourly']:
            weights = self.temporal_weights['hourly'][hour].copy()
            source = f"Hourly ({hour}:00)"
        elif day_of_week in self.temporal_weights['daily']:
            weights = self.temporal_weights['daily'][day_of_week].copy()
            day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            source = f"Daily ({day_names[day_of_week]})"
        else:
            weights = self.base_weights.copy()
            source = "Base (Default)"
        
        return weights, source
    
    def should_trade_now(self, current_time=None):
        """Enhanced trading time decision based on historical performance"""
        if current_time is None:
            current_time = datetime.now()
        
        hour = current_time.hour
        day_of_week = current_time.weekday()
        
        # Check hourly performance
        hourly_performance = self.temporal_performance['hourly'].get(hour, {})
        hourly_win_rate = hourly_performance.get('win_rate', 50)
        
        # Check daily performance
        daily_performance = self.temporal_performance['daily'].get(day_of_week, {})
        daily_win_rate = daily_performance.get('win_rate', 50)
        
        # Check combined performance
        combined_key = f"{day_of_week}_{hour}"
        combined_performance = self.temporal_performance['combined'].get(combined_key, {})
        combined_win_rate = combined_performance.get('win_rate', 50)
        
        # Decision logic: Trade if any metric is above 55% or if we have limited data
        should_trade = (
            hourly_win_rate > 55 or 
            daily_win_rate > 55 or 
            combined_win_rate > 55 or
            hourly_performance.get('total_trades', 0) < 10  # Trade if limited historical data
        )
        
        return should_trade, {
            'hourly_win_rate': hourly_win_rate,
            'daily_win_rate': daily_win_rate,
            'combined_win_rate': combined_win_rate,
            'hourly_trades': hourly_performance.get('total_trades', 0),
            'daily_trades': daily_performance.get('total_trades', 0),
            'combined_trades': combined_performance.get('total_trades', 0)
        }
    
    def get_temporal_insights(self):
        """Get insights about temporal trading patterns"""
        insights = {
            'best_hours': [],
            'worst_hours': [],
            'best_days': [],
            'worst_days': [],
            'best_combinations': []
        }
        
        # Best and worst hours
        hourly_win_rates = [(hour, perf['win_rate']) for hour, perf in self.temporal_performance['hourly'].items()]
        hourly_win_rates.sort(key=lambda x: x[1], reverse=True)
        
        insights['best_hours'] = hourly_win_rates[:3]  # Top 3 hours
        insights['worst_hours'] = hourly_win_rates[-3:]  # Bottom 3 hours
        
        # Best and worst days
        daily_win_rates = [(day, perf['win_rate']) for day, perf in self.temporal_performance['daily'].items()]
        daily_win_rates.sort(key=lambda x: x[1], reverse=True)
        
        insights['best_days'] = daily_win_rates[:3]
        insights['worst_days'] = daily_win_rates[-3:]
        
        # Best combinations
        combined_win_rates = [(combo, perf['win_rate']) for combo, perf in self.temporal_performance['combined'].items() if perf['total_trades'] >= 3]
        combined_win_rates.sort(key=lambda x: x[1], reverse=True)
        
        insights['best_combinations'] = combined_win_rates[:5]  # Top 5 combinations
        
        return insights
    
    def print_temporal_analysis(self):
        """Print comprehensive temporal analysis"""
        print("\n" + "="*80)
        print("🕐 TEMPORAL ADAPTIVE TRADING ANALYSIS")
        print("="*80)
        
        current_time = datetime.now()
        weights, source = self.get_adaptive_weights(current_time)
        should_trade, trade_metrics = self.should_trade_now(current_time)
        
        print(f"📅 Current Time: {current_time.strftime('%A, %Y-%m-%d %H:%M:%S')}")
        print(f"🎯 Current Adaptive Weights Source: {source}")
        print(f"⚖️ Current Weights: GPT={weights['gpt']:.3f}, Indicators={weights['indicators']:.3f}, RAG={weights['rag']:.3f}")
        print(f"🚦 Should Trade Now: {'✅ YES' if should_trade else '❌ NO'}")
        
        print(f"\n📊 Current Time Performance Metrics:")
        print(f"   🕐 Hourly Win Rate: {trade_metrics['hourly_win_rate']:.1f}% ({trade_metrics['hourly_trades']} trades)")
        print(f"   📅 Daily Win Rate: {trade_metrics['daily_win_rate']:.1f}% ({trade_metrics['daily_trades']} trades)")
        print(f"   🕐📅 Combined Win Rate: {trade_metrics['combined_win_rate']:.1f}% ({trade_metrics['combined_trades']} trades)")
        
        # Get insights
        insights = self.get_temporal_insights()
        
        print(f"\n🏆 TEMPORAL INSIGHTS:")
        print(f"   Best Hours: {[(f'{h}:00', f'{wr:.1f}%') for h, wr in insights['best_hours']]}")
        print(f"   Worst Hours: {[(f'{h}:00', f'{wr:.1f}%') for h, wr in insights['worst_hours']]}")
        
        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        print(f"   Best Days: {[(day_names[d], f'{wr:.1f}%') for d, wr in insights['best_days']]}")
        print(f"   Worst Days: {[(day_names[d], f'{wr:.1f}%') for d, wr in insights['worst_days']]}")
        
        print(f"   Best Time Combinations:")
        for combo, win_rate in insights['best_combinations']:
            day, hour = combo.split('_')
            day_name = day_names[int(day)]
            print(f"     {day_name} {hour}:00 - {win_rate:.1f}%")
    
    def save_temporal_weights(self, filename="temporal_weights.json"):
        """Save temporal weights to file"""
        weights_data = {
            'temporal_weights': self.temporal_weights,
            'temporal_performance': self.temporal_performance,
            'base_weights': self.base_weights,
            'last_updated': datetime.now().isoformat()
        }
        
        with open(filename, 'w') as f:
            json.dump(weights_data, f, indent=2, default=str)
        
        print(f"✅ Temporal weights saved to {filename}")
    
    def load_temporal_weights(self, filename="temporal_weights.json"):
        """Load temporal weights from file"""
        try:
            with open(filename, 'r') as f:
                weights_data = json.load(f)
            
            self.temporal_weights = weights_data.get('temporal_weights', {})
            self.temporal_performance = weights_data.get('temporal_performance', {})
            self.base_weights = weights_data.get('base_weights', self.base_weights)
            
            print(f"✅ Temporal weights loaded from {filename}")
            return True
            
        except FileNotFoundError:
            print(f"⚠️ File {filename} not found")
            return False
        except Exception as e:
            print(f"❌ Error loading temporal weights: {e}")
            return False


# Integration function for existing autotrade_m_enhanced.py
def integrate_temporal_adaptive_weights():
    """
    Integration function to be called from autotrade_m_enhanced.py
    Returns temporal trader instance for use in main trading loop
    """
    temporal_trader = TemporalAdaptiveTrader()
    return temporal_trader


def main():
    """Main function for testing temporal adaptive trading"""
    print("🚀 Testing Temporal Adaptive Trading System...")
    
    trader = TemporalAdaptiveTrader()
    trader.print_temporal_analysis()
    trader.save_temporal_weights()
    
    print("\n🎉 Temporal analysis complete!")


if __name__ == "__main__":
    main()
