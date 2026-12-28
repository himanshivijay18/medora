
import requests

url = "https://photon.komoot.io/api/"

search_queries = [
    "Narayana Clinic Harlur Bengaluru",
    "Narayana Clinic Haralur Road Bangalore",
    "Narayana Clinic Reliable Residency HSR Layout",
    "Cult Fit Haralur Main Road Bengaluru"
]

headers = {
    "User-Agent": "MedoraHospitalGeocoder/1.0"
}

try:
    for query in search_queries:

        print("\n" + "=" * 60)
        print("Searching:", query)

        params = {
            "q": query,
            "limit": 5
        }

        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()
        features = data.get("features", [])

        print("Total results:", len(features))

        for i, feature in enumerate(features, start=1):

            properties = feature["properties"]
            coordinates = feature["geometry"]["coordinates"]

            longitude = coordinates[0]
            latitude = coordinates[1]

            print(f"\nResult {i}")
            print("Name:", properties.get("name"))
            print("Street:", properties.get("street"))
            print("District:", properties.get("district"))
            print("City:", properties.get("city"))
            print("Postcode:", properties.get("postcode"))
            print("Latitude:", latitude)
            print("Longitude:", longitude)

            print(
                "Google Maps:",
                f"https://www.google.com/maps/@{latitude},{longitude},18z"
            )

except requests.exceptions.RequestException as e:
    print("Request Error:", e)

except ValueError as e:
    print("JSON Error:", e)
