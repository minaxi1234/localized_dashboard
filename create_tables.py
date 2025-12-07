# create_tables.py - Create database tables
from database import Base, engine
import asyncio

async def create_database_tables():
    print("Creating database tables...")
    
    # Create all tables defined in Base
    Base.metadata.create_all(bind=engine)
    
    print("✅ Database tables created successfully!")

if __name__ == "__main__":
    asyncio.run(create_database_tables())