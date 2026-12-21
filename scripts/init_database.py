
from database.connection import engine, Base

# Import all models so SQLAlchemy registers their tables.
from database.models import (
    Location,
    Sensor,
    Measurement,
    ExtractionJob
)

def main():
    print("\n[DATABASE] Initializing database...")

    Base.metadata.create_all(bind=engine)

    print("[DATABASE] Tables created successfully.")

    with engine.connect() as connection:
        result = connection.exec_driver_sql(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )

        tables = [row[0] for row in result.fetchall()]

    print("\n========== DATABASE TABLES ==========")

    for table in tables:
        print(table)

if __name__ == "__main__":
    main()
