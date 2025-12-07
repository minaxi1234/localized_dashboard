# services/news_service.py - Fetches and formats data from NewsAPI
import os
import httpx
from typing import List
from schemas import NewsItem

async def get_news_data(country: str) -> List[NewsItem]:
    
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        raise ValueError("NEWS_API_KEY not found in environment variables")

    
    url = "https://newsapi.org/v2/top-headlines"
    params = {
        "country": country.lower(), 
        "apiKey": api_key,
        "pageSize": 5 
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params, timeout=30.0)
            response.raise_for_status()
            data = response.json()
            
        except httpx.HTTPStatusError as e:
          
            error_msg = "Unknown error"
            try:
                error_data = e.response.json()
                error_msg = error_data.get("message", str(e.response.text))
            except:
                error_msg = e.response.text
            raise Exception(f"News API error: {e.response.status_code} - {error_msg}")
        except httpx.RequestError as e:
            raise Exception(f"Failed to connect to News API: {str(e)}")

    if data["status"] != "ok" or not data.get("articles"):
        return []  
    news_items = []
    for article in data["articles"][:5]:  
        if not article["title"] or article["title"] == "[Removed]":
            continue
            
        news_items.append(
            NewsItem(
                title=article["title"],
                source=article["source"]["name"],
                url=article["url"]
            )
        )
    
    return news_items