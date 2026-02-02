
import sys
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

sys.path.insert(0, os.getcwd())
load_dotenv(".env")

from backend.core.config import settings

def check_connection():
    url = settings.database_url
    print(f"Connecting to: {url.split('@')[-1] if url else 'None'}")
    if not url:
        print("No DATABASE_URL found.")
        return

    try:
        engine = create_engine(url)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("Connection successful! Result:", result.scalar())
    except Exception as e:
        print(f"Connection failed: {e}")

if __name__ == "__main__":
    check_connection()
