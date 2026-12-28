import psycopg2
import requests
import time

# Connect to PostgreSQL
conn = psycopg2.connect(
    host="localhost",
    database="medora_db",
    user="postgres",
    password="root",
    port="5432"
)

cursor = conn.cursor()

print("PostgreSQL connected successfully!")

# Fetch hospitals with missing coordinates
cursor.execute("""
    SELECT hospital_id, hospital_name, address
    FROM hospitals
    WHERE latitude IS NULL OR longitude IS NULL
""")

hospitals = cursor.fetchall()

url = "https://photon.komoot.io/api/"

headers = {
    "User-Agent": "MedoraHospitalGeocoder/1.0"
}

for hospital_id, hospital_name, address in hospitals:

    print("\nSearching:", hospital_name)

    params = {
        "q": hospital_name + ", Bengaluru, India",
        "limit": 5
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=30
    )

    data = response.json()

    features = data.get("features", [])

    if features:

        location = features[0]["geometry"]["coordinates"]

        longitude = location[0]
        latitude = location[1]

        properties = features[0]["properties"]

        print("Matched place:", properties.get("name"))
        print("City:", properties.get("city"))
        print("Latitude:", latitude)
        print("Longitude:", longitude)

        cursor.execute("""
            UPDATE hospitals
            SET latitude = %s,
                longitude = %s
            WHERE hospital_id = %s
        """, (latitude, longitude, hospital_id))

        conn.commit()

        print("Coordinates saved!")

    else:
        print("Location not found:", hospital_name)

    time.sleep(1)

cursor.close()
conn.close()

print("\nPhoton geocoding completed!")