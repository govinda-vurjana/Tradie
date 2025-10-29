"""
Data Analysis Enhancement for autotrade_m.py
Advanced clustering, pattern recognition, and decision optimization
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import silhouette_score, calinski_harabasz_score
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class TradingDataAnalyzer:
    def __init__(self, csv_path="enhanced_trade_snapshots.csv"):
        self.csv_path = csv_path
        self.data = None
        self.scaled_features = None
        self.clusters = None
        self.cluster_insights = {}
        
    def load_and_clean_data(self):
        """Load and clean the trading data"""
        try:
            self.data = pd.read_csv(self.csv_path)
            print(f"✅ Loaded {len(self.data)} trading records")
            
            # Clean and convert data types
            self._clean_data_types()
            self._handle_missing_values()
            self._create_derived_features()
            
            print(f"📊 Data shape after cleaning: {self.data.shape}")
            return True
            
        except FileNotFoundError:
            print(f"❌ File {self.csv_path} not found")
            return False
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return False
    
    def _clean_data_types(self):
        """Clean and convert data types"""
        # Convert numeric columns
        numeric_columns = [
            'trend_probability', 'trend_score', 'rsi', 'macd', 'macd_signal',
            'gpt_confidence', 'indicator_probability', 'rag_confidence',
            'decision_matrix_up', 'decision_matrix_down', 'decision_matrix_uncertain',
            'final_decision_score', 'dynamic_threshold', 'volatility_proxy',
            'risk_score'
        ]
        
        for col in numeric_columns:
            if col in self.data.columns:
                self.data[col] = pd.to_numeric(self.data[col], errors='coerce')
        
        # Convert timestamp
        if 'timestamp' in self.data.columns:
            self.data['timestamp'] = pd.to_datetime(self.data['timestamp'], errors='coerce')
            self.data['hour'] = self.data['timestamp'].dt.hour
            self.data['day_of_week'] = self.data['timestamp'].dt.dayofweek
        
        # Clean profit/loss
        if 'trade_profit_loss' in self.data.columns:
            self.data['profit_loss_numeric'] = self.data['trade_profit_loss'].str.extract(r'([+-]?\d+\.?\d*)').astype(float)
            self.data['is_profitable'] = self.data['profit_loss_numeric'] > 0
    
    def _handle_missing_values(self):
        """Handle missing values intelligently"""
        # Fill missing numeric values with median
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if self.data[col].isnull().sum() > 0:
                median_val = self.data[col].median()
                self.data[col].fillna(median_val, inplace=True)
                print(f"🔧 Filled {self.data[col].isnull().sum()} missing values in {col} with median: {median_val:.3f}")
    
    def _create_derived_features(self):
        """Create additional features for analysis"""
        # Market condition features
        if 'rsi' in self.data.columns:
            self.data['rsi_category'] = pd.cut(self.data['rsi'], 
                                            bins=[0, 30, 70, 100], 
                                            labels=['Oversold', 'Neutral', 'Overbought'])
        
        # Decision confidence categories
        if 'final_decision_score' in self.data.columns:
            self.data['confidence_category'] = pd.cut(self.data['final_decision_score'],
                                                   bins=[0, 0.5, 0.7, 1.0],
                                                   labels=['Low', 'Medium', 'High'])
        
        # Time-based features
        if 'hour' in self.data.columns:
            self.data['trading_session'] = pd.cut(self.data['hour'],
                                                bins=[0, 6, 12, 18, 24],
                                                labels=['Night', 'Morning', 'Afternoon', 'Evening'])
    
    def perform_clustering_analysis(self, n_clusters=5):
        """Perform K-means clustering on trading patterns"""
        print(f"🔍 Performing clustering analysis with {n_clusters} clusters...")
        
        # Select features for clustering
        clustering_features = [
            'trend_probability', 'trend_score', 'rsi', 'macd', 'macd_signal',
            'gpt_confidence', 'indicator_probability', 'rag_confidence',
            'decision_matrix_up', 'decision_matrix_down', 'decision_matrix_uncertain',
            'final_decision_score', 'risk_score'
        ]
        
        # Filter available features
        available_features = [col for col in clustering_features if col in self.data.columns]
        print(f"📊 Using {len(available_features)} features for clustering: {available_features}")
        
        if len(available_features) < 3:
            print("❌ Not enough features for clustering")
            return False
        
        # Prepare data for clustering
        X = self.data[available_features].copy()
        X = X.dropna()
        
        if len(X) < n_clusters:
            print(f"❌ Not enough data points ({len(X)}) for {n_clusters} clusters")
            return False
        
        # Scale features
        scaler = StandardScaler()
        self.scaled_features = scaler.fit_transform(X)
        
        # Perform K-means clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        self.clusters = kmeans.fit_predict(self.scaled_features)
        
        # Add cluster labels to data
        self.data.loc[X.index, 'cluster'] = self.clusters
        
        # Calculate clustering quality metrics
        silhouette_avg = silhouette_score(self.scaled_features, self.clusters)
        calinski_score = calinski_harabasz_score(self.scaled_features, self.clusters)
        
        print(f"✅ Clustering completed!")
        print(f"📊 Silhouette Score: {silhouette_avg:.3f}")
        print(f"📊 Calinski-Harabasz Score: {calinski_score:.3f}")
        
        return True
    
    def analyze_cluster_characteristics(self):
        """Analyze characteristics of each cluster"""
        if self.clusters is None:
            print("❌ No clustering performed yet")
            return
        
        print("\n🔍 Cluster Analysis:")
        print("=" * 60)
        
        for cluster_id in sorted(self.data['cluster'].unique()):
            if pd.isna(cluster_id):
                continue
                
            cluster_data = self.data[self.data['cluster'] == cluster_id]
            print(f"\n📊 Cluster {cluster_id} ({len(cluster_data)} trades):")
            
            # Basic statistics
            if 'profit_loss_numeric' in cluster_data.columns:
                avg_profit = cluster_data['profit_loss_numeric'].mean()
                win_rate = (cluster_data['is_profitable'].sum() / len(cluster_data)) * 100
                print(f"  💰 Average P&L: {avg_profit:.2f} ₹")
                print(f"  🎯 Win Rate: {win_rate:.1f}%")
            
            # Market regime distribution
            if 'market_regime' in cluster_data.columns:
                regime_counts = cluster_data['market_regime'].value_counts()
                print(f"  🌍 Market Regimes: {dict(regime_counts)}")
            
            # Decision confidence
            if 'final_decision_score' in cluster_data.columns:
                avg_confidence = cluster_data['final_decision_score'].mean()
                print(f"  🎯 Average Decision Confidence: {avg_confidence:.3f}")
            
            # Store cluster insights
            self.cluster_insights[cluster_id] = {
                'size': len(cluster_data),
                'avg_profit': avg_profit if 'profit_loss_numeric' in cluster_data.columns else 0,
                'win_rate': win_rate if 'profit_loss_numeric' in cluster_data.columns else 0,
                'avg_confidence': avg_confidence if 'final_decision_score' in cluster_data.columns else 0
            }
    
    def identify_winning_patterns(self):
        """Identify patterns that lead to profitable trades"""
        print("\n🎯 Winning Pattern Analysis:")
        print("=" * 60)
        
        if 'is_profitable' not in self.data.columns:
            print("❌ Profit/loss data not available")
            return
        
        profitable_trades = self.data[self.data['is_profitable'] == True]
        losing_trades = self.data[self.data['is_profitable'] == False]
        
        print(f"✅ Profitable trades: {len(profitable_trades)}")
        print(f"❌ Losing trades: {len(losing_trades)}")
        
        # Analyze winning conditions
        winning_conditions = {}
        
        # Market regime analysis
        if 'market_regime' in self.data.columns:
            regime_win_rates = profitable_trades['market_regime'].value_counts(normalize=True) * 100
            print(f"\n🌍 Winning Market Regimes:")
            for regime, rate in regime_win_rates.items():
                print(f"  {regime}: {rate:.1f}%")
                winning_conditions[f'regime_{regime}'] = rate
        
        # RSI analysis
        if 'rsi' in self.data.columns:
            profitable_rsi = profitable_trades['rsi'].describe()
            losing_rsi = losing_trades['rsi'].describe()
            print(f"\n📊 RSI Analysis:")
            print(f"  ✅ Profitable trades RSI: {profitable_rsi['mean']:.1f} ± {profitable_rsi['std']:.1f}")
            print(f"  ❌ Losing trades RSI: {losing_rsi['mean']:.1f} ± {losing_rsi['std']:.1f}")
        
        # Decision confidence analysis
        if 'final_decision_score' in self.data.columns:
            profitable_confidence = profitable_trades['final_decision_score'].describe()
            losing_confidence = losing_trades['final_decision_score'].describe()
            print(f"\n🎯 Decision Confidence Analysis:")
            print(f"  ✅ Profitable trades confidence: {profitable_confidence['mean']:.3f} ± {profitable_confidence['std']:.3f}")
            print(f"  ❌ Losing trades confidence: {losing_confidence['mean']:.3f} ± {losing_confidence['std']:.3f}")
        
        return winning_conditions
    
    def generate_trading_recommendations(self):
        """Generate trading recommendations based on analysis"""
        print("\n💡 Trading Recommendations:")
        print("=" * 60)
        
        recommendations = []
        
        # Best performing clusters
        if self.cluster_insights:
            best_cluster = max(self.cluster_insights.items(), key=lambda x: x[1]['win_rate'])
            cluster_id, stats = best_cluster
            print(f"🎯 Best performing cluster: {cluster_id}")
            print(f"   Win rate: {stats['win_rate']:.1f}%")
            print(f"   Average profit: {stats['avg_profit']:.2f} ₹")
            recommendations.append(f"Focus on trading patterns similar to cluster {cluster_id}")
        
        # Market regime recommendations
        if 'market_regime' in self.data.columns and 'is_profitable' in self.data.columns:
            regime_performance = self.data.groupby('market_regime')['is_profitable'].agg(['mean', 'count'])
            best_regime = regime_performance['mean'].idxmax()
            best_win_rate = regime_performance.loc[best_regime, 'mean'] * 100
            print(f"🌍 Best market regime: {best_regime} (Win rate: {best_win_rate:.1f}%)")
            recommendations.append(f"Trade more aggressively in {best_regime} markets")
        
        # Confidence threshold optimization
        if 'final_decision_score' in self.data.columns and 'is_profitable' in self.data.columns:
            # Find optimal confidence threshold
            thresholds = np.arange(0.5, 0.95, 0.05)
            optimal_threshold = 0.5
            best_win_rate = 0
            
            for threshold in thresholds:
                high_confidence_trades = self.data[self.data['final_decision_score'] >= threshold]
                if len(high_confidence_trades) > 0:
                    win_rate = (high_confidence_trades['is_profitable'].sum() / len(high_confidence_trades)) * 100
                    if win_rate > best_win_rate:
                        best_win_rate = win_rate
                        optimal_threshold = threshold
            
            print(f"🎯 Optimal confidence threshold: {optimal_threshold:.2f} (Win rate: {best_win_rate:.1f}%)")
            recommendations.append(f"Only trade when confidence >= {optimal_threshold:.2f}")
        
        # Time-based recommendations
        if 'hour' in self.data.columns and 'is_profitable' in self.data.columns:
            hourly_performance = self.data.groupby('hour')['is_profitable'].mean()
            best_hour = hourly_performance.idxmax()
            best_hour_rate = hourly_performance.max() * 100
            print(f"⏰ Best trading hour: {best_hour}:00 (Win rate: {best_hour_rate:.1f}%)")
            recommendations.append(f"Focus trading during hour {best_hour}:00")
        
        return recommendations
    
    def create_visualizations(self):
        """Create visualizations for data analysis"""
        print("\n📊 Creating visualizations...")
        
        try:
            # Set style
            plt.style.use('seaborn-v0_8')
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('Trading Data Analysis Dashboard', fontsize=16, fontweight='bold')
            
            # 1. Profit/Loss Distribution
            if 'profit_loss_numeric' in self.data.columns:
                axes[0, 0].hist(self.data['profit_loss_numeric'], bins=30, alpha=0.7, color='skyblue', edgecolor='black')
                axes[0, 0].axvline(0, color='red', linestyle='--', alpha=0.8)
                axes[0, 0].set_title('Profit/Loss Distribution')
                axes[0, 0].set_xlabel('Profit/Loss (₹)')
                axes[0, 0].set_ylabel('Frequency')
            
            # 2. RSI vs Profitability
            if 'rsi' in self.data.columns and 'is_profitable' in self.data.columns:
                profitable_rsi = self.data[self.data['is_profitable']]['rsi']
                losing_rsi = self.data[~self.data['is_profitable']]['rsi']
                
                axes[0, 1].hist(profitable_rsi, bins=20, alpha=0.7, label='Profitable', color='green')
                axes[0, 1].hist(losing_rsi, bins=20, alpha=0.7, label='Losing', color='red')
                axes[0, 1].set_title('RSI Distribution by Trade Outcome')
                axes[0, 1].set_xlabel('RSI')
                axes[0, 1].set_ylabel('Frequency')
                axes[0, 1].legend()
            
            # 3. Decision Confidence vs Profitability
            if 'final_decision_score' in self.data.columns and 'is_profitable' in self.data.columns:
                axes[1, 0].scatter(self.data['final_decision_score'], self.data['profit_loss_numeric'], 
                                  alpha=0.6, c=self.data['is_profitable'].map({True: 'green', False: 'red'}))
                axes[1, 0].set_title('Decision Confidence vs Profit/Loss')
                axes[1, 0].set_xlabel('Decision Confidence')
                axes[1, 0].set_ylabel('Profit/Loss (₹)')
            
            # 4. Cluster Performance
            if 'cluster' in self.data.columns and 'is_profitable' in self.data.columns:
                cluster_performance = self.data.groupby('cluster')['is_profitable'].mean()
                cluster_performance.plot(kind='bar', ax=axes[1, 1], color='lightcoral')
                axes[1, 1].set_title('Win Rate by Cluster')
                axes[1, 1].set_xlabel('Cluster')
                axes[1, 1].set_ylabel('Win Rate')
                axes[1, 1].tick_params(axis='x', rotation=45)
            
            plt.tight_layout()
            plt.savefig('trading_analysis_dashboard.png', dpi=300, bbox_inches='tight')
            print("✅ Dashboard saved as 'trading_analysis_dashboard.png'")
            
        except Exception as e:
            print(f"❌ Error creating visualizations: {e}")
    
    def export_insights(self, filename="trading_insights_report.txt"):
        """Export analysis insights to a text file"""
        print(f"\n📝 Exporting insights to {filename}...")
        
        with open(filename, 'w') as f:
            f.write("TRADING DATA ANALYSIS REPORT\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Data Source: {self.csv_path}\n")
            f.write(f"Total Records: {len(self.data)}\n\n")
            
            # Cluster insights
            if self.cluster_insights:
                f.write("CLUSTER ANALYSIS:\n")
                f.write("-" * 20 + "\n")
                for cluster_id, stats in self.cluster_insights.items():
                    f.write(f"Cluster {cluster_id}: Size={stats['size']}, Win Rate={stats['win_rate']:.1f}%, Avg Profit={stats['avg_profit']:.2f}₹\n")
                f.write("\n")
            
            # Trading recommendations
            recommendations = self.generate_trading_recommendations()
            f.write("TRADING RECOMMENDATIONS:\n")
            f.write("-" * 25 + "\n")
            for i, rec in enumerate(recommendations, 1):
                f.write(f"{i}. {rec}\n")
        
        print(f"✅ Insights exported to {filename}")
    
    def run_complete_analysis(self):
        """Run complete analysis pipeline"""
        print("🚀 Starting Complete Trading Data Analysis...")
        print("=" * 60)
        
        # Load and clean data
        if not self.load_and_clean_data():
            return False
        
        # Perform clustering
        if self.perform_clustering_analysis():
            self.analyze_cluster_characteristics()
        
        # Analyze winning patterns
        self.identify_winning_patterns()
        
        # Generate recommendations
        recommendations = self.generate_trading_recommendations()
        
        # Create visualizations
        self.create_visualizations()
        
        # Export insights
        self.export_insights()
        
        print("\n🎉 Analysis Complete!")
        return True


def main():
    """Main function to run the analysis"""
    analyzer = TradingDataAnalyzer()
    analyzer.run_complete_analysis()


if __name__ == "__main__":
    main()
