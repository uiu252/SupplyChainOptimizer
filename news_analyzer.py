import os
from dotenv import load_dotenv
from newsapi import NewsApiClient
from datetime import datetime, timedelta
import requests

# Load environment variables
load_dotenv()

class NewsAnalyzer:
    def __init__(self):
        api_key = os.getenv('NEWS_API_KEY')
        if not api_key:
            raise ValueError("NEWS_API_KEY not found in environment variables")
        self.newsapi = NewsApiClient(api_key=api_key)
        self.last_api_call = None

    def get_route_news(self, origin, destination):
        """Safe API call with rate limiting"""
        try:
            # Rate limit protection (1 call per 2 seconds)
            if self.last_api_call and (datetime.now() - self.last_api_call).seconds < 2:
                return self._get_cached_news()
            
            self.last_api_call = datetime.now()
            
            # More specific search query focusing on logistics and shipping
            search_query = f"({origin} OR {destination}) AND (logistics OR shipping OR maritime OR port OR cargo OR container OR freight) AND NOT (sports OR entertainment OR real estate)"
            
            news = self.newsapi.get_everything(
                q=search_query,
                language='en',
                page_size=5,  # Increased to get more relevant results
                sort_by='relevancy'
            )
            
            articles = news.get('articles', [])
            # Filter out irrelevant articles
            filtered_articles = [
                article for article in articles 
                if any(keyword in article.get('title', '').lower() or 
                      keyword in article.get('description', '').lower()
                      for keyword in ['logistics', 'shipping', 'maritime', 'port', 'cargo', 'container', 'freight'])
            ]
            
            return filtered_articles[:3]  # Return top 3 most relevant articles
        
        except Exception as e:
            print(f"NewsAPI Error: {str(e)}")
            return self._get_cached_news()

    def get_maritime_news(self):
        """General shipping industry news"""
        try:
            return self.newsapi.get_top_headlines(
                category='business',
                q='shipping OR maritime',
                language='en',
                page_size=3
            ).get('articles', [])
        except Exception:
            return self._get_cached_news()

    def _get_cached_news(self):
        """Fallback data when API fails"""
        return [{
            "title": "Shipping Industry Update",
            "description": "Check local port authorities for latest advisories.",
            "publishedAt": datetime.now().strftime('%Y-%m-%d'),
            "url": "#",
            "source": {"name": "System Cache"}
        }]

    # ... (keep your existing analyze_news, _generate_suggestions methods) ...

    def analyze_news(self, articles):
        """Analyze news articles and generate insights."""
        if not articles:
            return self.get_fallback_analysis()

        # Generate summary from titles and descriptions
        summary = self._generate_summary(articles)
        sentiment = self._analyze_sentiment(articles)
        
        return {
            "summary": summary,
            "sentiment": sentiment,
            "suggestions": self._generate_suggestions(sentiment),
            "articles": articles[:3]  # Include raw articles for display
        }

    def _generate_summary(self, articles):
        """Generate a concise summary from articles."""
        titles = [a.get('title', '') for a in articles[:3]]
        descriptions = [a.get('description', '') for a in articles[:3]]
        return " ".join(f"{title}: {desc[:100]}..." 
                      for title, desc in zip(titles, descriptions) if title and desc)

    def _analyze_sentiment(self, articles):
        """Determine overall sentiment from articles."""
        positive_words = {'improved', 'upgraded', 'completed', 'successful', 'efficient'}
        negative_words = {'delayed', 'closed', 'blocked', 'accident', 'problem', 'strike'}
        
        text = " ".join(a.get('title', '') + a.get('description', '') for a in articles).lower()
        pos = sum(1 for word in positive_words if word in text)
        neg = sum(1 for word in negative_words if word in text)
        
        return "positive" if pos > neg else "negative" if neg > pos else "neutral"

    def _generate_suggestions(self, sentiment):
        """Generate route suggestions based on sentiment."""
        suggestions = []
        if sentiment == "negative":
            suggestions.extend([
                "Consider alternative routes or timing",
                "Plan for additional buffer time",
                "Monitor weather conditions closely",
                "Check port congestion status"
            ])
        elif sentiment == "positive":
            suggestions.extend([
                "Proceed with planned route",
                "Monitor for any changes",
                "Keep regular updates on conditions"
            ])
        else:
            suggestions.extend([
                "Monitor conditions regularly",
                "Stay updated with port authorities",
                "Plan for potential delays"
            ])
        return suggestions

    def get_fallback_analysis(self):
        """Provide fallback analysis when no news is available."""
        return {
            "summary": "No recent news available. Please check local port authorities for updates.",
            "sentiment": "neutral",
            "suggestions": [
                "Check local port authorities",
                "Monitor weather conditions",
                "Stay updated with maritime authorities"
            ],
            "articles": self._get_cached_news()
        }

    def format_news_display(self, articles):
        """Format articles for display."""
        if not articles:
            return "No recent news available."
        
        formatted = []
        for article in articles:
            formatted.append(f"**{article['title']}**\n")
            formatted.append(f"{article['description']}\n")
            formatted.append(f"Source: {article['source']['name']}\n")
            formatted.append("---\n")
        
        return "\n".join(formatted)