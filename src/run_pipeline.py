"""Run the end-to-end data pipeline (clean -> analyze/visualize -> optional MySQL load)."""

import os
from pathlib import Path
from dotenv import load_dotenv

from clean_data import run_cleaning
from analyze_and_visualize import run_analysis

BASE_DIR = Path(__file__).resolve().parent.parent


def main() -> None:
    print("Step 1/3: Cleaning raw Olist datasets...")
    run_cleaning()

    print("\nStep 2/3: Running analytics, RFM clustering, and generating charts...")
    run_analysis()

    load_dotenv(BASE_DIR / ".env")
    password = os.getenv("DB_PASSWORD")
    if password and not password.startswith("replace_with_"):
        print("\nStep 3/3: Loading cleaned tables into MySQL...")
        from load_mysql import load_all_tables

        load_all_tables()
    else:
        print(
            "\nStep 3/3: Skipped MySQL load (.env not configured yet). "
            "Copy .env.example to .env with DB_PASSWORD and run `python src/load_mysql.py`."
        )


if __name__ == "__main__":
    main()
