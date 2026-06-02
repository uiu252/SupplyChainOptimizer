import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import pandas as pd
from datetime import datetime, timedelta
import random

class RouteOptimizer:
    def __init__(self):
        # Initialize ML model
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        
        # Simulated historical data (in a real system, this would come from a database)
        self.historical_data = self._generate_historical_data()
        
    def _generate_historical_data(self):
        """Generate simulated historical shipping data for training."""
        data = []
        routes = [
            ("hong kong", "new york city"),
            ("shanghai", "los angeles"),
            ("singapore", "rotterdam"),
            ("new york city", "rotterdam")
        ]
        
        for _ in range(1000):  # Generate 1000 historical records
            origin, destination = random.choice(routes)
            # Simulate features
            features = {
                'distance': random.uniform(5000, 15000),  # nautical miles
                'avg_wind_speed': random.uniform(5, 25),  # knots
                'port_congestion': random.uniform(0, 1),  # 0-1 scale
                'fuel_price': random.uniform(500, 800),  # USD per ton
                'season': random.randint(1, 4),  # 1-4 representing seasons
                'cargo_volume': random.uniform(0.5, 1.5)  # relative to capacity
            }
            
            # Simulate target variable (route efficiency score)
            efficiency = self._calculate_efficiency(features)
            
            data.append({
                **features,
                'efficiency': efficiency,
                'origin': origin,
                'destination': destination
            })
        
        return pd.DataFrame(data)
    
    def _calculate_efficiency(self, features):
        """Calculate route efficiency based on features."""
        # This is a simplified efficiency calculation
        # In a real system, this would be more complex
        base_efficiency = 0.7
        wind_impact = features['avg_wind_speed'] * 0.01
        congestion_impact = features['port_congestion'] * 0.2
        fuel_impact = (features['fuel_price'] - 500) / 1000
        season_impact = 0.1 if features['season'] in [2, 3] else 0  # Better in spring/summer
        
        return base_efficiency - wind_impact - congestion_impact - fuel_impact + season_impact
    
    def train(self):
        """Train the ML model on historical data."""
        if len(self.historical_data) == 0:
            return False
            
        # Prepare features and target
        features = ['distance', 'avg_wind_speed', 'port_congestion', 
                   'fuel_price', 'season', 'cargo_volume']
        X = self.historical_data[features]
        y = self.historical_data['efficiency']
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled, y)
        self.is_trained = True
        return True
    
    def predict_optimal_route(self, origin, destination, current_conditions):
        """Predict the optimal route based on current conditions."""
        if not self.is_trained:
            self.train()
            
        # Prepare current conditions
        features = {
            'distance': current_conditions.get('distance', 10000),
            'avg_wind_speed': current_conditions.get('wind_speed', 15),
            'port_congestion': current_conditions.get('port_congestion', 0.5),
            'fuel_price': current_conditions.get('fuel_price', 600),
            'season': current_conditions.get('season', (datetime.now().month % 12) // 3 + 1),
            'cargo_volume': current_conditions.get('cargo_volume', 1.0)
        }
        
        # Convert to DataFrame and scale
        X = pd.DataFrame([features])
        X_scaled = self.scaler.transform(X)
        
        # Predict efficiency
        efficiency = self.model.predict(X_scaled)[0]
        
        # Generate route suggestions based on efficiency
        if efficiency > 0.7:
            suggestion = "Proceed with standard route - conditions are optimal"
        elif efficiency > 0.5:
            suggestion = "Consider minor route adjustments for better efficiency"
        else:
            suggestion = "Strongly consider alternative routes - current conditions are suboptimal"
        
        return {
            'efficiency_score': efficiency,
            'suggestion': suggestion,
            'features_importance': dict(zip(features.keys(), 
                                         self.model.feature_importances_))
        }
    
    def explain_prediction(self, prediction):
        """Generate a human-readable explanation of the prediction."""
        features = prediction['features_importance']
        sorted_features = sorted(features.items(), key=lambda x: x[1], reverse=True)
        
        explanation = f"Route Efficiency Score: {prediction['efficiency_score']:.2f}\n\n"
        explanation += "Key Factors Affecting Route:\n"
        
        for feature, importance in sorted_features[:3]:  # Top 3 factors
            feature_name = feature.replace('_', ' ').title()
            explanation += f"- {feature_name}: {importance:.2%} impact\n"
        
        explanation += f"\nRecommendation: {prediction['suggestion']}"
        
        return explanation 