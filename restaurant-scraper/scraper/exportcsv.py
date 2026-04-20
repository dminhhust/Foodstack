import psycopg2
import csv
from datetime import datetime

# =========================
# DATABASE CONFIG
# =========================

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "restaurant_ai",
    "user": "postgres",
    "password": "123456"
}

# =========================
# EXPORT FUNCTION
# =========================

def export_restaurants():

    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    filename = f"restaurants_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    query = """
    SELECT *
    FROM restaurants
    """

    cur.execute(query)

    rows = cur.fetchall()
    columns = [desc[0] for desc in cur.description]

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        # write header
        writer.writerow(columns)

        # write rows
        writer.writerows(rows)

    cur.close()
    conn.close()

    print(f"Exported to {filename}")


# =========================

if __name__ == "__main__":
    export_restaurants()