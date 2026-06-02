# Supply Chain Route Optimizer

A maritime shipping route analysis dashboard that combines ML-based efficiency scoring, real-time weather forecasts, and logistics news sentiment to help evaluate shipping decisions.

## What It Does

Enter an origin and destination port city and the app will:

- Plot the maritime shipping lane on an interactive map with hazard markers
- Score route efficiency using a Random Forest model trained on 1,000 synthetic shipping records across variables including wind speed, port congestion, fuel price, cargo volume, and seasonality
- Pull live 7-day weather forecasts for both ports via OpenWeatherMap
- Fetch and analyze recent logistics/shipping news via NewsAPI, flagging positive or negative sentiment that may affect the route

## Tech Stack

- **Frontend**: Streamlit, Folium
- **ML**: scikit-learn (RandomForestRegressor), pandas, NumPy
- **APIs**: OpenWeatherMap (geocoding + weather), NewsAPI (logistics news)
- **Other**: python-dotenv, geopy, osmnx

## Setup

```bash
git clone https://github.com/uiu252/SupplyChainOptimizer.git
cd SupplyChainOptimizer
pip install -r requirements.txt
```

Create a `.env` file in the root directory:

```
OPENWEATHER_API_KEY=your_key_here
NEWS_API_KEY=your_key_here
```

Then run:

```bash
streamlit run app.py
```

## Supported Routes

Hardcoded sea lane waypoints are included for the following major shipping corridors:

- Hong Kong → New York City (Trans-Pacific via Panama Canal)
- Shanghai → Los Angeles (North Pacific)
- Singapore → Rotterdam (Suez Canal)
- New York City → Rotterdam (North Atlantic)
- Cape Town → Rotterdam (Cape Route)

Any other city pair falls back to a direct great-circle line.

## Project Structure

```
├── app.py               # Streamlit UI, map rendering, weather + news display
├── route_optimizer.py   # Random Forest model, feature engineering, efficiency prediction
├── news_analyzer.py     # NewsAPI integration, sentiment analysis, rate limiting
├── requirements.txt
└── .env                 # API keys (not committed)
```
