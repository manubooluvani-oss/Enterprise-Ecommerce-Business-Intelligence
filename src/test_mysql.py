import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

password = os.getenv("DB_PASSWORD")
if not password or password.startswith("replace_with_"):
    raise SystemExit("Set your actual MySQL password in the local .env file first.")

url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER", "root"),
    password=password,
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME", "ecommerce_analytics"),
)
engine = create_engine(url)

try:
    with engine.connect() as connection:
        version, database = connection.execute(
            text("SELECT VERSION(), DATABASE()")
        ).one()
        print("MySQL connection successful.")
        print("MySQL version:", version)
        print("Database:", database)
except Exception as exc:
    print("MySQL connection failed:", exc)
finally:
    engine.dispose()
