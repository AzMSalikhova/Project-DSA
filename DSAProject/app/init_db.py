import sqlite3
import pandas as pd
from pathlib import Path

from app.database import Base, engine
from app.database import DB_PATH


BASE_DIR = Path(__file__).resolve().parent.parent
EXCEL_PATH = BASE_DIR / "Airline_Operations_Analytics_Dataset.xlsx"


def init_db():
    Base.metadata.create_all(engine)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='flights'")
    if cursor.fetchone():
        cursor.execute("SELECT COUNT(*) FROM flights")
        if cursor.fetchone()[0] > 0:
            conn.close()
            return

    print("Загрузка данных из Excel...")
    df = pd.read_excel(EXCEL_PATH)

    # Переименовываем все колонки в snake_case
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]

    df.to_sql("flights", con=engine, if_exists="append", index=False)
    conn.close()
    print("База успешно заполнена!")