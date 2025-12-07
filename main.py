from http.client import HTTPException
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from cache_config import setup_redis
from fastapi_cache.decorator import cache
from contextlib import asynccontextmanager
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import get_db
from auth_utils import create_access_token, verify_token
from schemas import UserCreate, UserLogin, Token
from services.user_service import create_user, authenticate_user

import os
import asyncio
from dotenv import load_dotenv
from schemas import DashboardResponse, WeatherData, NewsItem
from services.weather_service import get_weather_data
from services.news_service import get_news_data

load_dotenv()

app= FastAPI(title="Local Dashboard API", version="1.0.0")

security = HTTPBearer()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: initialize Redis
    await setup_redis()
    print("🚀 Application startup with Redis cache")
    yield
    # Shutdown: cleanup (Redis handles its own connection closing)
    print("👋 Application shutdown")

app = FastAPI(title="Local Dashboard API", version="1.0.0", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_root():
  return FileResponse("static/index.html")

#  Mock API endpoint - Frontend will call this
@cache(expire=300)
@app.get("/api/dashboard", response_model=DashboardResponse)
async def get_dashboard(city: str = "London", country: str = "UK"):
    try:
        # Fetch data from both external APIs CONCURRENTLY (at the same time)
        weather_task = get_weather_data(city, country)
        news_task = get_news_data(country)
        
        weather, news = await asyncio.gather(weather_task, news_task, return_exceptions=True)
        
        # Check if any task returned an exception
        if isinstance(weather, Exception):
            raise weather
        if isinstance(news, Exception):
            raise news
            
    except Exception as e:
        # If any service fails, return an error response
        raise HTTPException(
            status_code=503,
            detail=f"Failed to fetch data from external services: {str(e)}"
        )
    
    # Combine everything into the final response
    return DashboardResponse(
        location=f"{city}, {country}",
        weather=weather,
        news=news
    )
# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Local Dashboard API"}

# User registration endpoint
@app.post("/api/register", response_model=Token)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user.
    """
    # Check if user already exists
    from services.user_service import get_user_by_username
    db_user = get_user_by_username(db, user.username)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Create new user
    create_user(db, user)
    
    # Create access token
    access_token = create_access_token(data={"sub": user.username})
    
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/api/login", response_model=Token)
async def login(user: UserLogin, db: Session = Depends(get_db)):
    """
    Login user and get access token.
    """
    # Authenticate user
    authenticated_user = authenticate_user(db, user.username, user.password)
    if not authenticated_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token = create_access_token(data={"sub": user.username})
    
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/api/protected")
async def protected_endpoint(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Example protected endpoint that requires authentication.
    """
    token = credentials.credentials
    payload = verify_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    username = payload.get("sub")
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )
    
    from services.user_service import get_user_by_username
    user = get_user_by_username(db, username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    
    return {
        "message": f"Hello {username}!",
        "user_id": user.id,
        "email": user.email
    }

