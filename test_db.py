# test_db.py - Test database connection
from database import database, get_db
import asyncio

async def test_connection():
    print("Testing database connection...")
    
    # Connect to database
    await database.connect()
    
    # Execute a simple query
    result = await database.fetch_one("SELECT version()")
    print(f"✅ PostgreSQL version: {result[0]}")
    
    # Check if users table exists
    result = await database.fetch_one(
        "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'users')"
    )
    print(f"✅ Users table exists: {result[0]}")
    
    await database.disconnect()

if __name__ == "__main__":
    asyncio.run(test_connection())