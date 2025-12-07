from pydantic import BaseModel
from typing import List, Optional


class WeatherData(BaseModel):
  temp:float
  description: str
  humidity: int

class NewsItem(BaseModel):
  title: str
  source: str
  url: str

class DashboardResponse(BaseModel):
  location: str
  weather: WeatherData
  news: List[NewsItem]

class UserBase(BaseModel):
    email: str
    username: str

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None



