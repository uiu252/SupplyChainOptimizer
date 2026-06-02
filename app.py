import streamlit as st
import osmnx as ox
import networkx as nx
import folium
from folium import plugins
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut
import random
import json
from pathlib import Path
from news_analyzer import NewsAnalyzer
import requests
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from route_optimizer import RouteOptimizer

# Load environment variables
load_dotenv()

# Initialize services
geolocator = Nominatim(user_agent="supply_chain_optimizer")
news_analyzer = NewsAnalyzer()
route_optimizer = RouteOptimizer()

def get_coordinates(city_name):
    """Get coordinates for a city name using OpenWeatherMap API."""
    try:
        api_key = os.getenv('OPENWEATHER_API_KEY')
        if not api_key:
            st.error("OpenWeatherMap API key not found")
            return None
            
        # Use OpenWeatherMap's geocoding API
        url = f"http://api.openweathermap.org/geo/1.0/direct?q={city_name}&limit=1&appid={api_key}"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data:
                return data[0]['lat'], data[0]['lon']
            else:
                st.warning(f"Could not find coordinates for {city_name}. Please try a different city name.")
                return None
        else:
            st.error(f"Error getting coordinates for {city_name}: {response.status_code}")
            return None
            
    except requests.exceptions.Timeout:
        st.error(f"Timeout while getting coordinates for {city_name}. Please try again.")
        return None
    except Exception as e:
        st.error(f"Error getting coordinates for {city_name}: {str(e)}")
        return None

def get_route(origin, destination):
    """Find route between two cities using coordinates."""
    try:
        st.write("Getting coordinates...")
        # Get coordinates for origin and destination
        origin_coords = get_coordinates(origin)
        dest_coords = get_coordinates(destination)
        
        if not origin_coords or not dest_coords:
            st.error("Could not find coordinates for one or both cities. Please try different city names.")
            return None, None
        
        # Define major shipping routes with realistic sea lane waypoints
        shipping_routes = {
            # Asia to North America (Trans-Pacific Route)
            ("hong kong", "new york city"): [
                origin_coords,  # Hong Kong
                (22.0, 114.5),  # South China Sea
                (13.0, 120.0),  # West Philippine Sea
                (25.0, 135.0),  # East of Japan
                (35.0, 180.0),  # Mid-Pacific
                (35.0, -160.0),  # East Pacific
                (35.0, -120.0),  # West Coast approach
                dest_coords  # New York City (via Panama Canal)
            ],
            ("shanghai", "los angeles"): [
                origin_coords,  # Shanghai
                (30.0, 125.0),  # East China Sea
                (35.0, 150.0),  # Northwest Pacific
                (40.0, -170.0),  # North Pacific
                (35.0, -140.0),  # Northeast Pacific
                (34.0, -120.0),  # California coast
                dest_coords
            ],
            # Asia to Europe (Suez Route)
            ("singapore", "rotterdam"): [
                origin_coords,  # Singapore
                (5.0, 95.0),  # Malacca Strait
                (10.0, 80.0),  # Bay of Bengal
                (15.0, 65.0),  # Arabian Sea
                (20.0, 40.0),  # Red Sea approach
                (30.0, 32.0),  # Suez Canal
                (35.0, 20.0),  # Mediterranean
                (40.0, 10.0),  # Central Mediterranean
                (45.0, 0.0),   # Gibraltar approach
                (51.0, 4.0),   # North Sea
                dest_coords
            ],
            # North America to Europe (North Atlantic Route)
            ("new york city", "rotterdam"): [
                origin_coords,  # New York
                (40.0, -70.0),  # Northwest Atlantic
                (45.0, -40.0),  # Mid-Atlantic
                (50.0, -20.0),  # Northeast Atlantic
                (52.0, 4.0),   # North Sea
                dest_coords
            ],
            # Africa to Europe (Cape Route)
            ("cape town", "rotterdam"): [
                origin_coords,  # Cape Town
                (-35.0, 20.0),  # South Atlantic
                (-20.0, 5.0),   # West Africa coast
                (0.0, 0.0),    # Gulf of Guinea
                (20.0, -20.0),  # Northwest Africa
                (35.0, -10.0),  # Iberian coast
                (45.0, 0.0),    # Bay of Biscay
                dest_coords
            ],
            # Default route for other city pairs (great circle)
            "default": [
                origin_coords,
                dest_coords
            ]
        }
        
        # Try to find a specific route
        route_key = (origin.lower(), destination.lower())
        if route_key in shipping_routes:
            return shipping_routes[route_key], [origin_coords, dest_coords]
        
        # If no specific route found, try reverse route
        reverse_key = (destination.lower(), origin.lower())
        if reverse_key in shipping_routes:
            return list(reversed(shipping_routes[reverse_key])), [origin_coords, dest_coords]
        
        # If no route found, return direct line
        return shipping_routes["default"], [origin_coords, dest_coords]
        
    except Exception as e:
        st.error(f"Error finding route: {str(e)}")
        return None, None
    


def generate_hazards(route_coords):
    """Generate random hazards along the route."""
    if not route_coords:
        return []
    
    hazards = []
    num_hazards = random.randint(2, 3)
    hazard_types = ["Storm", "Border Delay", "Toll Increase"]
    
    for _ in range(num_hazards):
        # Pick a random point along the route
        point = random.choice(route_coords)
        hazard_type = random.choice(hazard_types)
        hazards.append({
            "type": hazard_type,
            "location": point,
            "description": f"{hazard_type} detected near this location"
        })
    
    return hazards

def create_map(route_coords, hazards, start_end_coords):
    """Create an interactive Folium map for shipping routes."""
    if not route_coords:
        return None
    
    # Calculate center of the map
    center_lat = sum(coord[0] for coord in route_coords) / len(route_coords)
    center_lon = sum(coord[1] for coord in route_coords) / len(route_coords)
    
    # Create map with lower zoom level for ocean routes
    m = folium.Map(
        location=[center_lat, center_lon], 
        zoom_start=2,
        width='100%',
        height='800px'  # Increased height
    )
    
    # Add route with shipping lane style
    folium.PolyLine(
        route_coords,
        weight=2,
        color='#1E90FF',  # Dodger blue
        opacity=0.8,
        dash_array='5, 5'  # Dashed line for shipping routes
    ).add_to(m)
    
    # Add start and end markers with port icons
    if start_end_coords:
        folium.Marker(
            start_end_coords[0],
            popup=f'Origin Port: {start_end_coords[0]}',
            icon=folium.Icon(color='green', icon='anchor', prefix='fa')
        ).add_to(m)
        
        folium.Marker(
            start_end_coords[1],
            popup=f'Destination Port: {start_end_coords[1]}',
            icon=folium.Icon(color='red', icon='anchor', prefix='fa')
        ).add_to(m)
    
    # Add hazards with warning icons
    for hazard in hazards:
        folium.Marker(
            hazard['location'],
            popup=hazard['description'],
            icon=folium.Icon(color='orange', icon='exclamation-triangle', prefix='fa')
        ).add_to(m)
    
    return m


def display_news_analysis(origin, destination):
    analyzer = NewsAnalyzer()
    
    # --- AI Analysis Section ---
    st.subheader("🛳️ Route Analysis")
    
    # Get route-specific news
    with st.spinner("Analyzing shipping conditions..."):
        try:
            articles = analyzer.get_route_news(origin, destination)
            if articles:
                # Generate a focused summary
                summary = f"**Shipping Conditions between {origin} and {destination}:**\n\n"
                
                # Add key points from articles
                key_points = []
                for article in articles[:3]:  # Use top 3 articles
                    if article.get('description'):
                        key_points.append(article['description'])
                
                # Combine key points into a concise summary
                summary += " ".join(key_points)[:200] + "..."
                
                # Add sentiment analysis
                sentiment = analyzer._analyze_sentiment(articles)
                sentiment_emoji = "😊" if sentiment == "positive" else "😟" if sentiment == "negative" else "😐"
                summary += f"\n\n**Overall Status:** {sentiment_emoji} {sentiment.title()}"
                
                st.write(summary)
                
                # Add source attribution
                st.caption(f"Sources: {', '.join(article['source']['name'] for article in articles[:3])}")
            else:
                st.info("News analysis is currently unavailable. Please check your NewsAPI key configuration.")
        except Exception as e:
            st.info("News analysis is currently unavailable. Please check your NewsAPI key configuration.")
    
    # --- Route Recommendations ---
    st.subheader("📋 General Recommendations")
    recommendations = [
        "Monitor weather conditions along the route",
        "Check port congestion status before arrival",
        "Consider alternative routes if weather conditions are severe",
        "Plan for potential delays at major ports",
        "Stay updated with local maritime authorities"
    ]
    
    for recommendation in recommendations:
        st.write(f"• {recommendation}")
    
    # --- Detailed News Articles ---
    with st.expander("📰 Detailed News Articles"):
        st.info("News articles are currently unavailable. Please check your NewsAPI key configuration.")

def get_weather_forecast(lat, lon, city_name):
    """Get 7-day weather forecast for a location."""
    try:
        api_key = os.getenv('OPENWEATHER_API_KEY')
        if not api_key:
            return None
            
        # Get weather data
        url = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        response = requests.get(url)
        data = response.json()
        
        if 'list' not in data:
            return None
            
        # Process daily forecasts
        daily_forecasts = []
        current_date = None
        
        for item in data['list']:
            forecast_date = datetime.fromtimestamp(item['dt']).date()
            
            if current_date != forecast_date:
                current_date = forecast_date
                daily_forecasts.append({
                    'date': forecast_date,
                    'temp': item['main']['temp'],
                    'description': item['weather'][0]['description'],
                    'wind_speed': item['wind']['speed'],
                    'humidity': item['main']['humidity']
                })
                
                if len(daily_forecasts) >= 7:  # Get only 7 days
                    break
        
        return daily_forecasts
    except Exception as e:
        st.error(f"Error getting weather forecast: {str(e)}")
        return None

def display_weather_forecast(origin, destination):
    """Display weather forecast for both cities."""
    st.subheader("🌤️ 7-Day Weather Forecast")
    
    # Get coordinates for both cities
    origin_coords = get_coordinates(origin)
    dest_coords = get_coordinates(destination)
    
    if not origin_coords or not dest_coords:
        st.warning("Could not get coordinates for weather forecast")
        return
    
    # Create two columns for the forecasts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"**{origin}**")
        origin_forecast = get_weather_forecast(origin_coords[0], origin_coords[1], origin)
        if origin_forecast:
            for day in origin_forecast:
                st.write(f"**{day['date'].strftime('%A, %B %d')}**")
                st.write(f"Temperature: {day['temp']}°C")
                st.write(f"Weather: {day['description'].title()}")
                st.write(f"Wind: {day['wind_speed']} m/s")
                st.write(f"Humidity: {day['humidity']}%")
                st.write("---")
    
    with col2:
        st.markdown(f"**{destination}**")
        dest_forecast = get_weather_forecast(dest_coords[0], dest_coords[1], destination)
        if dest_forecast:
            for day in dest_forecast:
                st.write(f"**{day['date'].strftime('%A, %B %d')}**")
                st.write(f"Temperature: {day['temp']}°C")
                st.write(f"Weather: {day['description'].title()}")
                st.write(f"Wind: {day['wind_speed']} m/s")
                st.write(f"Humidity: {day['humidity']}%")
                st.write("---")

def display_route_analysis(origin, destination, route_coords):
    """Display ML-based route analysis."""
    st.subheader("🤖 AI Route Analysis")
    
    # Get current conditions (simulated for demo)
    current_conditions = {
        'distance': sum(abs(route_coords[i][0] - route_coords[i-1][0]) + 
                       abs(route_coords[i][1] - route_coords[i-1][1]) 
                       for i in range(1, len(route_coords))),
        'wind_speed': random.uniform(5, 25),  # Simulated current wind speed
        'port_congestion': random.uniform(0, 1),  # Simulated port congestion
        'fuel_price': random.uniform(500, 800),  # Simulated fuel price
        'cargo_volume': random.uniform(0.5, 1.5)  # Simulated cargo volume
    }
    
    # Get ML prediction
    prediction = route_optimizer.predict_optimal_route(origin, destination, current_conditions)
    
    # Display results
    st.write("### Route Efficiency Analysis")
    st.write(f"**Efficiency Score:** {prediction['efficiency_score']:.2f}/1.00")
    
    # Display feature importance as a bar chart
    features = prediction['features_importance']
    st.write("### Key Factors")
    for feature, importance in sorted(features.items(), key=lambda x: x[1], reverse=True):
        feature_name = feature.replace('_', ' ').title()
        st.progress(importance, text=f"{feature_name}: {importance:.1%}")
    
    # Display recommendation
    st.write("### AI Recommendation")
    st.info(prediction['suggestion'])
    
    # Display current conditions
    st.write("### Current Conditions")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Wind Speed", f"{current_conditions['wind_speed']:.1f} knots")
        st.metric("Port Congestion", f"{current_conditions['port_congestion']:.0%}")
    with col2:
        st.metric("Fuel Price", f"${current_conditions['fuel_price']:.0f}/ton")
        st.metric("Cargo Volume", f"{current_conditions['cargo_volume']:.1f}x capacity")

def main():
    st.title("Supply Chain Route Optimizer")
    
    # Create two columns with adjusted width ratio
    col1, col2 = st.columns([3, 1])
    
    with col2:
        # Input fields
        origin = st.text_input("Origin City")
        destination = st.text_input("Destination City")
        optimization = st.selectbox(
            "Optimize for:",
            ["Time ⏱️", "Cost 💰"]
        )
        
        if st.button("Find Route"):
            if origin and destination:
                with st.spinner("Finding route and analyzing conditions..."):
                    # Get route
                    route_coords, start_end_coords = get_route(origin, destination)
                    if route_coords:
                        # Generate hazards
                        hazards = generate_hazards(route_coords)
                        # Create map
                        m = create_map(route_coords, hazards, start_end_coords)
                        if m:
                            st.session_state['map'] = m
                            # Display AI route analysis
                            display_route_analysis(origin, destination, route_coords)
                            # Display news analysis
                            display_news_analysis(origin, destination)
                            # Display weather forecast
                            display_weather_forecast(origin, destination)
                    else:
                        st.error("Could not find route between these cities. Please try different cities.")
            else:
                st.warning("Please enter both origin and destination cities.")
    
    with col1:
        # Display map
        if 'map' in st.session_state:
            st.components.v1.html(st.session_state['map']._repr_html_(), height=800)
        else:
            st.info("Enter cities and click 'Find Route' to see the map")

if __name__ == "__main__":
    main() 