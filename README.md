
# StockVision AI — AI Stock Market Predictor

An intelligent stock market forecasting and financial
analytics system developed using multivariate Long
Short-Term Memory (LSTM) neural networks.

The application supports 10 Indian and American stocks,
technical feature engineering, interactive financial
charts, next-session price forecasting, model evaluation
and downloadable prediction reports.

## Project Information

- Project Title: AI Stock Market Predictor
- Project Type: B.Tech Capstone Project
- Department: Computer Science and Engineering
- Institution: Shri Shankaracharya Technical Campus, Bhilai
- Project Guide: Prof. Neha Taori
- Batch: 2027

## Project Author

| Name |
| Sheikh Aatif Hussain |

## Project Overview

StockVision AI is a deep learning-based stock market
prediction system that uses historical stock prices,
trading volume and technical indicators to forecast
the adjusted closing price of the next trading session.

The system implements individual multivariate LSTM
models for 10 companies listed on NASDAQ and NSE.

Unlike conventional price-based forecasting, the
advanced model predicts the next-session return and
converts it into an estimated stock price.

## Key Features

- Individual trained LSTM models for 10 companies
- Support for NASDAQ and NSE stock exchanges
- Automatic USD and INR currency switching
- Historical stock price analysis
- Latest available market data through Yahoo Finance
- Offline prediction using saved historical datasets
- Automatic historical data fallback
- Interactive line and candlestick charts
- Multiple historical chart periods
- Next trading session price forecasting
- Bullish and bearish forecast indicators
- Technical feature engineering
- Company-specific model evaluation
- Training and validation loss visualization
- Actual versus predicted price comparison
- Persistence baseline comparison
- Original versus advanced Apple model comparison
- Downloadable individual prediction reports
- Downloadable combined model evaluation summary
- Responsive financial analytics dashboard

## Supported Stocks

| Company | Ticker | Exchange | Currency |
|---|---|---|---|
| Apple | AAPL | NASDAQ | USD |
| Microsoft | MSFT | NASDAQ | USD |
| Alphabet | GOOGL | NASDAQ | USD |
| Amazon | AMZN | NASDAQ | USD |
| NVIDIA | NVDA | NASDAQ | USD |
| Tesla | TSLA | NASDAQ | USD |
| Reliance Industries | RELIANCE.NS | NSE | INR |
| Tata Consultancy Services | TCS.NS | NSE | INR |
| Infosys | INFY.NS | NSE | INR |
| HDFC Bank | HDFCBANK.NS | NSE | INR |

## Technology Stack

### Programming and Backend

- Python 3.11
- Flask

### Machine Learning and Deep Learning

- TensorFlow
- Keras
- LSTM Neural Networks
- Scikit-learn
- Joblib

### Data Collection and Processing

- Yahoo Finance (yfinance)
- Pandas
- NumPy
- pandas-market-calendars

### Data Visualization

- Matplotlib
- Plotly

### Frontend

- HTML5
- CSS3
- JavaScript

### Development Tools

- Visual Studio Code
- Git
- GitHub

## System Architecture

```mermaid
flowchart TD
    A[Historical Market Data] --> B[Data Cleaning]
    B --> C[Technical Feature Engineering]
    C --> D[Chronological Dataset Split]
    D --> E[Feature and Target Standardization]
    E --> F[60 Session Input Sequences]
    F --> G[Multivariate LSTM Model]
    G --> H[Predicted Return]
    H --> I[Next Session Price Forecast]
    I --> J[Flask REST API]
    J --> K[Interactive Web Dashboard]
    G --> L[Model Evaluation]
    L --> K
```

## Technical Input Features

The advanced model uses 12 technical features:

| No. | Feature |
|---|---|
| 1 | Daily Return |
| 2 | SMA 20 Ratio |
| 3 | SMA 50 Ratio |
| 4 | EMA 12 Ratio |
| 5 | EMA 26 Ratio |
| 6 | Relative Strength Index (RSI) |
| 7 | MACD Ratio |
| 8 | MACD Signal Ratio |
| 9 | Rolling Volatility |
| 10 | Volume Change |
| 11 | High-Low Price Range |
| 12 | Open-Close Price Change |

## Advanced LSTM Architecture

| Layer | Configuration |
|---|---|
| Input | 60 trading sessions x 12 features |
| LSTM Layer 1 | 64 units |
| Dropout | 20% |
| LSTM Layer 2 | 32 units |
| Dropout | 20% |
| Dense Layer | 16 units, ReLU |
| Output Layer | 1 unit, Linear |

### Training Configuration

- Trainable parameters: 32,673
- Optimizer: Adam
- Initial learning rate: 0.001
- Loss function: Huber Loss
- Maximum epochs: 40
- Batch size: 32
- Early stopping: Enabled
- Learning rate reduction: Enabled
- Feature scaling: StandardScaler
- Target scaling: StandardScaler
- Random seed: 42

Training, validation and testing datasets are divided
chronologically. Scalers are fitted on training data
to reduce data leakage.

## Prediction Methodology

The model predicts the next-session stock return.

Predicted Price = Current Price x (1 + Predicted Return)

Predicted Change (%) = Predicted Return x 100

The next trading date is determined using the
corresponding stock exchange calendar.

## Model Evaluation Metrics

The models are evaluated using:

- Mean Absolute Error (MAE)
- Root Mean Square Error (RMSE)
- Mean Absolute Percentage Error (MAPE)
- Coefficient of Determination (R²)
- Directional Accuracy

The persistence baseline assumes that the next
session's closing price equals the current closing price.

## Experimental Results

| Stock | MAE | RMSE | MAPE (%) | R² | Direction (%) |
|---|---:|---:|---:|---:|---:|
| RELIANCE.NS | 13.3468 | 17.9949 | 0.9637 | 0.9551 | 45.80 |
| HDFCBANK.NS | 8.0546 | 10.9765 | 0.9699 | 0.9874 | 47.48 |
| AAPL | 3.0818 | 4.4395 | 1.1141 | 0.9686 | 54.18 |
| TCS.NS | 32.7349 | 45.7066 | 1.2877 | 0.9839 | 47.48 |
| INFY.NS | 17.1252 | 23.7063 | 1.3680 | 0.9835 | 43.28 |
| MSFT | 6.0015 | 8.7961 | 1.3852 | 0.9700 | 49.59 |
| GOOGL | 4.6978 | 6.5778 | 1.4570 | 0.9735 | 54.13 |
| AMZN | 3.6889 | 5.1854 | 1.5543 | 0.9326 | 52.07 |
| NVDA | 3.6906 | 4.7541 | 1.8966 | 0.8996 | 50.00 |
| TSLA | 9.4152 | 11.9676 | 2.3163 | 0.9084 | 49.59 |

MAE and RMSE are expressed in each stock's local
currency. They should not be directly compared across
different currencies and price scales.

The models were evaluated on chronological test
datasets ending on 31 August 2026. Test starting
dates and sample counts vary between stocks.

## Original vs Advanced Apple LSTM

| Metric | Original LSTM | Advanced LSTM |
|---|---:|---:|
| Input Features | 1 | 12 |
| MAE | 15.0289 | 3.0818 |
| RMSE | 18.6912 | 4.4395 |
| MAPE (%) | 5.1965 | 1.1141 |
| R² | 0.4442 | 0.9686 |

The advanced model substantially reduced prediction
error compared with the original price-based model.

## Research Findings

- All 10 advanced LSTM models were trained successfully.
- Mean MAPE across the models was approximately 1.4313%.
- Reliance achieved the lowest MAPE of 0.9637%.
- HDFC Bank achieved the highest R² score of 0.9874.
- Apple achieved the highest directional accuracy
  of 54.18%.
- Apple was the only advanced model to outperform
  its persistence baseline in terms of MAE.

These findings indicate that low price prediction
errors do not necessarily imply reliable market
direction forecasting or profitable trading strategies.

## Project Structure

```text
AI-Stock-Market-Predictor/
|
|-- app.py
|-- market_data.py
|-- stock_config.py
|-- feature_engineering.py
|-- train_advanced_model.py
|-- train_multiple_stocks.py
|-- download_data.py
|-- inspect_data.py
|-- preprocess_data.py
|-- train_model.py
|-- evaluate_model.py
|
|-- data/
|   |-- raw/
|   |-- processed/
|   |-- advanced/
|       |-- historical/
|       |-- AAPL/
|       |-- MSFT/
|       |-- GOOGL/
|       |-- AMZN/
|       |-- NVDA/
|       |-- TSLA/
|       |-- RELIANCE.NS/
|       |-- TCS.NS/
|       |-- INFY.NS/
|       |-- HDFCBANK.NS/
|
|-- models/
|   |-- lstm_model.keras
|   |-- scaler.pkl
|   |-- advanced/
|
|-- static/
|   |-- images/
|   |-- style.css
|   |-- script.js
|   |-- plotly.min.js
|
|-- templates/
|   |-- index.html
|
|-- requirements.txt
|-- README.md
|-- .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/AatifHussaiin/AI-Stock-Market-Predictor.git
cd AI-Stock-Market-Predictor
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Prepare Model and Data Files

The application requires the trained models, scalers,
historical datasets and evaluation files.

If these files are not included in the repository,
obtain the authorized project assets or regenerate
the required datasets and models using the provided
training scripts.

### 6. Start the Application

```bash
python app.py
```

Open the following URL in a web browser:

http://127.0.0.1:5000

## Application Usage

1. Select a company from the dropdown menu.
2. Explore historical stock price movements.
3. Choose a line or candlestick chart.
4. Select historical or latest market data mode.
5. Click Generate AI Prediction.
6. View the predicted price and expected change.
7. Explore model evaluation metrics.
8. Compare LSTM performance with the baseline.
9. Download prediction reports in CSV format.

## Prediction Modes

### Historical Mode

Uses locally saved historical market data.
Designed to work without an internet connection
when all required project assets are available.

### Latest Market Data Mode

Downloads recent daily market data from Yahoo Finance.

The application filters incomplete trading sessions
using exchange calendars.

Data availability depends on the external provider.
If downloading fails, the application attempts to
use saved historical data instead.

## API Endpoints

| Endpoint | Purpose |
|---|---|
| / | Dashboard |
| /api/stocks | Supported companies |
| /api/historical | Historical stock data |
| /api/metrics | Model evaluation metrics |
| /api/predictions | Historical test predictions |
| /api/predict | Next-session price forecast |
| /api/summary | All model results |
| /api/chart/<ticker>/<chart_name> | Evaluation charts |
| /api/download/<ticker> | Individual CSV report |
| /api/download-summary | Combined CSV report |

## Limitations

- Stock prices are affected by unpredictable events.
- Historical performance does not guarantee future results.
- Most trained models did not outperform the
  persistence baseline.
- The system does not currently analyze news sentiment.
- Forecasts are based on daily adjusted prices,
  not real-time exchange quotations.
- Latest data availability depends on Yahoo Finance.
- Models may require periodic retraining.
- Transaction costs and trading profitability
  have not been evaluated.

## Future Scope

- Financial news sentiment analysis
- Transformer-based forecasting
- GRU and hybrid neural network models
- Walk-forward validation
- Automated periodic model retraining
- Additional stocks and market indices
- Prediction uncertainty intervals
- Portfolio analytics
- Cloud deployment
- Mobile application integration

## Acknowledgement

I express our gratitude to Prof. Neha Taori and the
Department of Computer Science and Engineering,
Shri Shankaracharya Technical Campus, Bhilai,
for their guidance and support throughout the project.

## Disclaimer

StockVision AI is developed for academic and
educational research purposes.

The forecasts generated by this application are
experimental estimates and do not constitute
financial or investment advice.

Market data is obtained through Yahoo Finance.
Use and redistribution of third-party market data
are subject to the applicable provider terms.
