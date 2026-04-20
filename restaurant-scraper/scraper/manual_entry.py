import requests
import psycopg2
import time
from dataclasses import dataclass

# =========================
# CONFIG
# =========================

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "restaurant_ai",
    "user": "postgres",
    "password": "123456"
}

HEADERS = {
    "User-Agent": "restaurant-ai/1.0"
}

# =========================
# DATA MODEL
# =========================

@dataclass
class RestaurantInput:
    name: str
    address: str
    city: str = "Hanoi"


# =========================
# NOMINATIM SEARCH
# =========================

def search_place(name, address="", city="Hanoi"):

    query = f"{name} {address} {city} Vietnam"

    url = "https://nominatim.openstreetmap.org/search"

    params = {
        "q": query,
        "format": "json",
        "limit": 5,
        "addressdetails": 1
    }

    response = requests.get(
        url,
        params=params,
        headers=HEADERS
    )

    response.raise_for_status()

    time.sleep(1)  # respect rate limit

    return response.json()


# =========================
# PARSE RESULT
# =========================

def parse_result(item):

    return {
        "name": item.get("display_name").split(",")[0],
        "address": item.get("display_name"),
        "lat": item.get("lat"),
        "lon": item.get("lon"),
        "cuisine": "unknown",
        "source": "manual_nominatim"
    }


# =========================
# DATABASE INSERT
# =========================

def insert_restaurant(data):

    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    query = """
    INSERT INTO restaurants
    (name, cuisine, address, latitude, longitude, source)
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    cur.execute(query, (
        data["name"],
        data["cuisine"],
        data["address"],
        data["lat"],
        data["lon"],
        data["source"]
    ))

    conn.commit()

    cur.close()
    conn.close()


# =========================
# MAIN AGENT
# =========================

def manual_add():

    print("Manual Restaurant Entry")
    print("======================")

    name = input("Restaurant name: ")
    address = input("Address (optional): ")

    results = search_place(name, address)

    if not results:
        print("No result found")
        return

    print("\nFound results:\n")

    for i, r in enumerate(results):
        print(f"{i+1}. {r['display_name']}")

    choice = int(input("\nSelect number: ")) - 1

    selected = results[choice]

    data = parse_result(selected)

    insert_restaurant(data)

    print("\nRestaurant added successfully")


# =========================

if __name__ == "__main__":
    manual_add()