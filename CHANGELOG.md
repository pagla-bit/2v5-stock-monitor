# Changelog

All notable changes to the Enhanced Stock Dashboard will be documented in this file.

## [2.5.0] - 2024-10-31

### ✨ Added
- **Weighted Ensemble Predictions**: ML models now use configurable weights instead of simple majority voting
  - Default weights: Random Forest (0.2), XGBoost (0.2), ARIMA+GARCH (0.15), LSTM (0.2), RNN (0.15), Monte Carlo (0.1)
  - Sidebar controls to adjust weights in real-time
  - Normalized weight display in ensemble results
  
- **Enhanced News Sources**: Added two new news aggregation sources
  - MarketWatch integration with article scraping
  - Investing.com integration with article scraping
  - Now supports 4 total sources: Finviz, Google News, MarketWatch, Investing.com
  
- **Content-Based Sentiment Analysis**: FinBERT now analyzes full article content
  - Automatic article content extraction from URLs
  - Falls back to headline analysis if content unavailable
  - More accurate sentiment scores based on complete context
  - Indicates whether analysis used 'content' or 'title'

### 🔄 Changed
- **Simplified UI**: Replaced market cap group selection with single "Stock to Observe" input
  - Primary stock input for focused analysis
  - Optional "Additional Tickers" field for comparison
  - Cleaner, more intuitive workflow
  
- **Enhanced Ensemble Display**: 
  - Shows weighted scores alongside agreement percentage
  - Expandable section to view current model weights
  - More detailed explanation of ensemble calculation

### 🐛 Fixed
- Improved error handling in news scraping functions
- Better fallback mechanisms when article content is unavailable
- More robust cache clearing for new news sources

### 📝 Documentation
- Updated README.md with v2.5 features
- Updated QUICKSTART.md with new configuration options
- Added CHANGELOG.md for version tracking
- Updated in-app documentation and disclaimers

## [2.3.0] - Previous Version

### Features
- Modular architecture with 9 specialized modules
- Multi-source news (Finviz, Google News)
- FinBERT sentiment analysis on headlines
- 6 ML models with simple majority voting
- Comprehensive technical indicators
- Strategy backtesting with risk management
- Monte Carlo price simulations

---

**Note**: This is version 2.5.0. For full feature list, see README.md
