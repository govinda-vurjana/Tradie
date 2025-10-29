"""
Enhanced Trading Performance Reporter
Generates detailed reports for GPT, Indicators, RAG win rates and temporal analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class TradingPerformanceReporter:
    def __init__(self, csv_path="enhanced_trade_snapshots.csv"):
        self.csv_path = csv_path
        self.data = None
        self.load_data()
    
    def load_data(self):
        """Load and prepare trading data"""
        try:
            self.data = pd.read_csv(self.csv_path)
            print(f"✅ Loaded {len(self.data)} trading records")
            
            # Convert timestamp and create time features
            self.data['timestamp'] = pd.to_datetime(self.data['timestamp'], errors='coerce')
            self.data['hour'] = self.data['timestamp'].dt.hour
            self.data['day_of_week'] = self.data['timestamp'].dt.dayofweek
            self.data['day_name'] = self.data['timestamp'].dt.day_name()
            self.data['week_number'] = self.data['timestamp'].dt.isocalendar().week
            self.data['month'] = self.data['timestamp'].dt.month
            
            # Clean profit/loss data
            if 'trade_profit_loss' in self.data.columns:
                self.data['profit_loss_numeric'] = self.data['trade_profit_loss'].str.extract(r'([+-]?\d+\.?\d*)').astype(float)
                self.data['is_profitable'] = self.data['profit_loss_numeric'] > 0
            
            # Create signal accuracy columns
            self._create_signal_accuracy_columns()
            
        except FileNotFoundError:
            print(f"❌ File {self.csv_path} not found")
        except Exception as e:
            print(f"❌ Error loading data: {e}")
    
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
    
    def generate_system_performance_report(self):
        """Generate detailed performance report for each system"""
        print("\n" + "="*80)
        print("🎯 TRADING SYSTEMS PERFORMANCE REPORT")
        print("="*80)
        print(f"📅 Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📊 Total Trades Analyzed: {len(self.data)}")
        print(f"📈 Date Range: {self.data['timestamp'].min()} to {self.data['timestamp'].max()}")
        
        # Overall Performance
        if 'is_profitable' in self.data.columns:
            overall_win_rate = (self.data['is_profitable'].sum() / len(self.data)) * 100
            total_profit = self.data['profit_loss_numeric'].sum()
            avg_profit_per_trade = self.data['profit_loss_numeric'].mean()
            
            print(f"\n🏆 OVERALL PERFORMANCE:")
            print(f"   Win Rate: {overall_win_rate:.2f}%")
            print(f"   Total P&L: {total_profit:.2f} ₹")
            print(f"   Average P&L per Trade: {avg_profit_per_trade:.2f} ₹")
        
        # Individual System Performance
        systems = [
            ('GPT', 'gpt_signal', 'gpt_correct', 'gpt_confidence'),
            ('Technical Indicators', 'indicator_trend', 'indicator_correct', 'indicator_probability'),
            ('RAG System', 'rag_prediction', 'rag_correct', 'rag_confidence')
        ]
        
        for system_name, signal_col, correct_col, confidence_col in systems:
            if signal_col in self.data.columns and correct_col in self.data.columns:
                self._print_system_performance(system_name, signal_col, correct_col, confidence_col)
        
        return self._get_system_metrics()
    
    def _print_system_performance(self, system_name, signal_col, correct_col, confidence_col):
        """Print performance metrics for a specific system"""
        print(f"\n🤖 {system_name.upper()} PERFORMANCE:")
        
        # Filter trades where this system provided signals
        system_trades = self.data[self.data[signal_col].notna() & (self.data[signal_col] != 'UNCERTAIN')]
        
        if len(system_trades) == 0:
            print(f"   ❌ No valid signals found")
            return
        
        # Calculate metrics
        total_signals = len(system_trades)
        correct_signals = system_trades[correct_col].sum()
        accuracy = (correct_signals / total_signals) * 100 if total_signals > 0 else 0
        
        # Win rate when system's signal was followed
        followed_trades = system_trades[system_trades['final_action'] != 'uncertain']
        if len(followed_trades) > 0:
            win_rate = (followed_trades['is_profitable'].sum() / len(followed_trades)) * 100
            avg_profit = followed_trades['profit_loss_numeric'].mean()
        else:
            win_rate = 0
            avg_profit = 0
        
        # Confidence analysis
        if confidence_col in self.data.columns:
            avg_confidence = system_trades[confidence_col].mean()
            high_conf_trades = system_trades[system_trades[confidence_col] > 0.7]
            if len(high_conf_trades) > 0:
                high_conf_accuracy = (high_conf_trades[correct_col].sum() / len(high_conf_trades)) * 100
            else:
                high_conf_accuracy = 0
        else:
            avg_confidence = 0
            high_conf_accuracy = 0
        
        print(f"   📊 Total Signals: {total_signals}")
        print(f"   🎯 Signal Accuracy: {accuracy:.2f}%")
        print(f"   💰 Win Rate (when followed): {win_rate:.2f}%")
        print(f"   💵 Average P&L (when followed): {avg_profit:.2f} ₹")
        print(f"   🔮 Average Confidence: {avg_confidence:.3f}")
        print(f"   ⭐ High Confidence (>70%) Accuracy: {high_conf_accuracy:.2f}%")
        
        # Signal distribution
        signal_dist = system_trades[signal_col].value_counts()
        print(f"   📈 Signal Distribution: {dict(signal_dist)}")
    
    def generate_temporal_analysis_report(self):
        """Generate detailed temporal analysis report"""
        print("\n" + "="*80)
        print("⏰ TEMPORAL TRADING ANALYSIS REPORT")
        print("="*80)
        
        if 'is_profitable' not in self.data.columns:
            print("❌ Profit/loss data not available for temporal analysis")
            return
        
        # Hourly Analysis
        print(f"\n🕐 HOURLY PERFORMANCE ANALYSIS:")
        hourly_stats = self.data.groupby('hour').agg({
            'is_profitable': ['count', 'sum', 'mean'],
            'profit_loss_numeric': 'mean'
        }).round(3)
        
        hourly_stats.columns = ['Total_Trades', 'Winning_Trades', 'Win_Rate', 'Avg_PnL']
        hourly_stats['Win_Rate'] = hourly_stats['Win_Rate'] * 100
        
        print(hourly_stats.to_string())
        
        # Best and worst hours
        best_hour = hourly_stats['Win_Rate'].idxmax()
        worst_hour = hourly_stats['Win_Rate'].idxmin()
        print(f"\n   🏆 Best Trading Hour: {best_hour}:00 (Win Rate: {hourly_stats.loc[best_hour, 'Win_Rate']:.1f}%)")
        print(f"   📉 Worst Trading Hour: {worst_hour}:00 (Win Rate: {hourly_stats.loc[worst_hour, 'Win_Rate']:.1f}%)")
        
        # Day of Week Analysis
        print(f"\n📅 DAY OF WEEK PERFORMANCE ANALYSIS:")
        daily_stats = self.data.groupby('day_name').agg({
            'is_profitable': ['count', 'sum', 'mean'],
            'profit_loss_numeric': 'mean'
        }).round(3)
        
        daily_stats.columns = ['Total_Trades', 'Winning_Trades', 'Win_Rate', 'Avg_PnL']
        daily_stats['Win_Rate'] = daily_stats['Win_Rate'] * 100
        
        # Reorder by day of week
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily_stats = daily_stats.reindex([day for day in day_order if day in daily_stats.index])
        
        print(daily_stats.to_string())
        
        # Best and worst days
        best_day = daily_stats['Win_Rate'].idxmax()
        worst_day = daily_stats['Win_Rate'].idxmin()
        print(f"\n   🏆 Best Trading Day: {best_day} (Win Rate: {daily_stats.loc[best_day, 'Win_Rate']:.1f}%)")
        print(f"   📉 Worst Trading Day: {worst_day} (Win Rate: {daily_stats.loc[worst_day, 'Win_Rate']:.1f}%)")
        
        return hourly_stats, daily_stats
    
    def generate_system_temporal_analysis(self):
        """Analyze which system works best at different times"""
        print("\n" + "="*80)
        print("🕐🤖 SYSTEM PERFORMANCE BY TIME ANALYSIS")
        print("="*80)
        
        systems = [
            ('GPT', 'gpt_correct'),
            ('Indicators', 'indicator_correct'),
            ('RAG', 'rag_correct')
        ]
        
        # Hourly system performance
        print(f"\n📊 SYSTEM ACCURACY BY HOUR:")
        hourly_system_performance = {}
        
        for system_name, correct_col in systems:
            if correct_col in self.data.columns:
                hourly_accuracy = self.data.groupby('hour')[correct_col].mean() * 100
                hourly_system_performance[system_name] = hourly_accuracy
        
        if hourly_system_performance:
            hourly_df = pd.DataFrame(hourly_system_performance).round(2)
            print(hourly_df.to_string())
            
            # Find best system for each hour
            print(f"\n🏆 BEST SYSTEM BY HOUR:")
            for hour in hourly_df.index:
                best_system = hourly_df.loc[hour].idxmax()
                best_accuracy = hourly_df.loc[hour].max()
                print(f"   {hour:02d}:00 - {best_system} ({best_accuracy:.1f}% accuracy)")
        
        # Daily system performance
        print(f"\n📅 SYSTEM ACCURACY BY DAY OF WEEK:")
        daily_system_performance = {}
        
        for system_name, correct_col in systems:
            if correct_col in self.data.columns:
                daily_accuracy = self.data.groupby('day_name')[correct_col].mean() * 100
                daily_system_performance[system_name] = daily_accuracy
        
        if daily_system_performance:
            daily_df = pd.DataFrame(daily_system_performance).round(2)
            
            # Reorder by day of week
            day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            daily_df = daily_df.reindex([day for day in day_order if day in daily_df.index])
            
            print(daily_df.to_string())
            
            # Find best system for each day
            print(f"\n🏆 BEST SYSTEM BY DAY:")
            for day in daily_df.index:
                best_system = daily_df.loc[day].idxmax()
                best_accuracy = daily_df.loc[day].max()
                print(f"   {day} - {best_system} ({best_accuracy:.1f}% accuracy)")
        
        return hourly_df if 'hourly_df' in locals() else None, daily_df if 'daily_df' in locals() else None
    
    def _get_system_metrics(self):
        """Return system metrics as dictionary for programmatic use"""
        metrics = {}
        
        systems = [
            ('gpt', 'gpt_signal', 'gpt_correct', 'gpt_confidence'),
            ('indicators', 'indicator_trend', 'indicator_correct', 'indicator_probability'),
            ('rag', 'rag_prediction', 'rag_correct', 'rag_confidence')
        ]
        
        for system_key, signal_col, correct_col, confidence_col in systems:
            if signal_col in self.data.columns and correct_col in self.data.columns:
                system_trades = self.data[self.data[signal_col].notna() & (self.data[signal_col] != 'UNCERTAIN')]
                
                if len(system_trades) > 0:
                    accuracy = (system_trades[correct_col].sum() / len(system_trades)) * 100
                    followed_trades = system_trades[system_trades['final_action'] != 'uncertain']
                    win_rate = (followed_trades['is_profitable'].sum() / len(followed_trades)) * 100 if len(followed_trades) > 0 else 0
                    
                    metrics[system_key] = {
                        'accuracy': accuracy,
                        'win_rate': win_rate,
                        'total_signals': len(system_trades),
                        'signals_followed': len(followed_trades)
                    }
        
        return metrics
    
    def create_performance_visualizations(self):
        """Create comprehensive performance visualizations"""
        print("\n📊 Creating performance visualizations...")
        
        try:
            fig, axes = plt.subplots(2, 3, figsize=(20, 12))
            fig.suptitle('Trading Performance Dashboard', fontsize=16, fontweight='bold')
            
            # 1. System Accuracy Comparison
            metrics = self._get_system_metrics()
            if metrics:
                systems = list(metrics.keys())
                accuracies = [metrics[sys]['accuracy'] for sys in systems]
                
                axes[0, 0].bar(systems, accuracies, color=['skyblue', 'lightgreen', 'lightcoral'])
                axes[0, 0].set_title('System Accuracy Comparison')
                axes[0, 0].set_ylabel('Accuracy (%)')
                axes[0, 0].set_ylim(0, 100)
                
                for i, acc in enumerate(accuracies):
                    axes[0, 0].text(i, acc + 1, f'{acc:.1f}%', ha='center')
            
            # 2. Hourly Win Rate
            if 'hour' in self.data.columns and 'is_profitable' in self.data.columns:
                hourly_win_rate = self.data.groupby('hour')['is_profitable'].mean() * 100
                axes[0, 1].plot(hourly_win_rate.index, hourly_win_rate.values, marker='o', linewidth=2)
                axes[0, 1].set_title('Win Rate by Hour')
                axes[0, 1].set_xlabel('Hour of Day')
                axes[0, 1].set_ylabel('Win Rate (%)')
                axes[0, 1].grid(True, alpha=0.3)
            
            # 3. Daily Win Rate
            if 'day_name' in self.data.columns and 'is_profitable' in self.data.columns:
                day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                daily_win_rate = self.data.groupby('day_name')['is_profitable'].mean() * 100
                daily_win_rate = daily_win_rate.reindex([day for day in day_order if day in daily_win_rate.index])
                
                axes[0, 2].bar(range(len(daily_win_rate)), daily_win_rate.values, color='lightblue')
                axes[0, 2].set_title('Win Rate by Day of Week')
                axes[0, 2].set_xlabel('Day of Week')
                axes[0, 2].set_ylabel('Win Rate (%)')
                axes[0, 2].set_xticks(range(len(daily_win_rate)))
                axes[0, 2].set_xticklabels(daily_win_rate.index, rotation=45)
            
            # 4. System Performance Heatmap (Hour)
            systems = ['gpt_correct', 'indicator_correct', 'rag_correct']
            available_systems = [sys for sys in systems if sys in self.data.columns]
            
            if available_systems and 'hour' in self.data.columns:
                hourly_system_data = []
                for sys in available_systems:
                    hourly_accuracy = self.data.groupby('hour')[sys].mean() * 100
                    hourly_system_data.append(hourly_accuracy.values)
                
                im = axes[1, 0].imshow(hourly_system_data, cmap='RdYlGn', aspect='auto', vmin=0, vmax=100)
                axes[1, 0].set_title('System Accuracy Heatmap (by Hour)')
                axes[1, 0].set_xlabel('Hour of Day')
                axes[1, 0].set_ylabel('System')
                axes[1, 0].set_yticks(range(len(available_systems)))
                axes[1, 0].set_yticklabels([sys.replace('_correct', '').upper() for sys in available_systems])
                plt.colorbar(im, ax=axes[1, 0], label='Accuracy (%)')
            
            # 5. Profit Distribution
            if 'profit_loss_numeric' in self.data.columns:
                axes[1, 1].hist(self.data['profit_loss_numeric'], bins=30, alpha=0.7, color='skyblue', edgecolor='black')
                axes[1, 1].axvline(0, color='red', linestyle='--', alpha=0.8)
                axes[1, 1].set_title('Profit/Loss Distribution')
                axes[1, 1].set_xlabel('Profit/Loss (₹)')
                axes[1, 1].set_ylabel('Frequency')
            
            # 6. Confidence vs Performance
            if 'final_decision_score' in self.data.columns and 'is_profitable' in self.data.columns:
                confidence_bins = pd.cut(self.data['final_decision_score'], bins=10)
                conf_performance = self.data.groupby(confidence_bins)['is_profitable'].mean() * 100
                
                bin_centers = [interval.mid for interval in conf_performance.index]
                axes[1, 2].plot(bin_centers, conf_performance.values, marker='o', linewidth=2)
                axes[1, 2].set_title('Win Rate vs Decision Confidence')
                axes[1, 2].set_xlabel('Decision Confidence')
                axes[1, 2].set_ylabel('Win Rate (%)')
                axes[1, 2].grid(True, alpha=0.3)
            
            plt.tight_layout()
            plt.savefig('trading_performance_dashboard.png', dpi=300, bbox_inches='tight')
            print("✅ Performance dashboard saved as 'trading_performance_dashboard.png'")
            
        except Exception as e:
            print(f"❌ Error creating visualizations: {e}")
    
    def export_detailed_report(self, filename="detailed_trading_report.txt"):
        """Export comprehensive trading report"""
        print(f"\n📝 Exporting detailed report to {filename}...")
        
        with open(filename, 'w') as f:
            f.write("COMPREHENSIVE TRADING PERFORMANCE REPORT\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Data Source: {self.csv_path}\n")
            f.write(f"Total Records: {len(self.data)}\n\n")
            
            # System metrics
            metrics = self._get_system_metrics()
            f.write("SYSTEM PERFORMANCE SUMMARY:\n")
            f.write("-" * 40 + "\n")
            for system, data in metrics.items():
                f.write(f"{system.upper()}:\n")
                f.write(f"  Accuracy: {data['accuracy']:.2f}%\n")
                f.write(f"  Win Rate: {data['win_rate']:.2f}%\n")
                f.write(f"  Total Signals: {data['total_signals']}\n\n")
            
            # Temporal analysis
            hourly_stats, daily_stats = self.generate_temporal_analysis_report()
            
            f.write("\nOPTIMAL TRADING RECOMMENDATIONS:\n")
            f.write("-" * 40 + "\n")
            if hourly_stats is not None:
                best_hours = hourly_stats.nlargest(3, 'Win_Rate').index.tolist()
                f.write(f"Best Trading Hours: {best_hours}\n")
            
            if daily_stats is not None:
                best_days = daily_stats.nlargest(2, 'Win_Rate').index.tolist()
                f.write(f"Best Trading Days: {best_days}\n")
        
        print(f"✅ Detailed report exported to {filename}")
    
    def run_complete_analysis(self):
        """Run complete performance analysis"""
        print("🚀 Starting Complete Trading Performance Analysis...")
        
        if self.data is None:
            print("❌ No data available for analysis")
            return
        
        # Generate all reports
        self.generate_system_performance_report()
        self.generate_temporal_analysis_report()
        self.generate_system_temporal_analysis()
        
        # Create visualizations
        self.create_performance_visualizations()
        
        # Export detailed report
        self.export_detailed_report()
        
        print("\n🎉 Complete Performance Analysis Finished!")
        print("📊 Check the generated files:")
        print("   - trading_performance_dashboard.png")
        print("   - detailed_trading_report.txt")


def main():
    """Main function to run performance analysis"""
    reporter = TradingPerformanceReporter()
    reporter.run_complete_analysis()


if __name__ == "__main__":
    main()
