# Supply Chain Route Optimizer

A simple route optimization tool that finds land routes between cities and simulates hazard detection.

## Features

- Find land routes between two cities using OpenStreetMap data
- Simulate hazards (weather/conflicts) along the route
- Interactive map visualization
- Simple Streamlit UI

## Setup

1. Clone this repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file with your API keys (optional):
```
OPENWEATHERMAP_API_KEY=your_key_here
NEWS_API_KEY=your_key_here
```

4. Run the application:
```bash
streamlit run app.py
```

## Usage

1. Enter origin and destination cities
2. Select optimization criteria (Time or Cost)
3. Click "Find Route" to see the optimized path and hazards

## Note

This is a minimum viable product. For production use, consider:
- Adding error handling for API failures
- Implementing caching
- Adding more sophisticated hazard detection
- Including real-time weather data 
