import os
import httpx
from schemas import WeatherData




async def get_weather_data(city: str, country: str) -> WeatherData:

  api_key = os.getenv("OPENWEATHER_API_KEY")
  if not api_key:
    raise ValueError("OPENWEATHER_API_KEY not found in environment variable")
  
  url = f"http://api.openweathermap.org/data/2.5/weather"
  params = {
    "q": f"{city},{country}",
    "appid": api_key,
    "units": "metric"
  }

  async with httpx.AsyncClient() as client:
    try:
      response = await client.get(url, params=params, timeout=30.0)
      data = response.json()
    except httpx.HTTPStatusError as e:
            print(f"DEBUG OpenWeather Error: Status={e.response.status_code}, Text={e.response.text}")  # ADD THIS LINE
            raise Exception(f"Weather API error: {e.response.status_code} - {e.response.text}")
    except httpx.RequestError as e:
        raise Exception(f"Failed to connect to Weather API: {str(e)}")
    
    weather_info = data["weather"][0]
    main_data = data["main"]

    return WeatherData(
      temp=main_data["temp"],
      description=weather_info["description"].capitalize(),
      humidity=main_data["humidity"]
    )
