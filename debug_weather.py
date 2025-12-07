import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

async def test():
    api_key = os.getenv("OPENWEATHER_API_KEY")
    print(f"API Key loaded (first 10 chars): {api_key[:10]}...")
    print(f"Full key: {api_key}")
    
    import httpx
    city = "Mumbai"
    country = "IN"
    
    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": f"{city},{country}",
        "appid": api_key,
        "units": "metric"
    }
    
    print(f"\nMaking request to OpenWeatherMap with params: {params}")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params, timeout=10.0)
            print(f"Response status: {response.status_code}")
            print(f"Response text: {response.text[:200]}...")  # First 200 chars
            response.raise_for_status()
            data = response.json()
            print(f"\nSuccess! Temperature: {data['main']['temp']}°C")
        except Exception as e:
            print(f"\nError: {type(e).__name__}: {e}")

if __name__ == "__main__":
    asyncio.run(test())