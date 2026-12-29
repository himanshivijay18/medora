
from backend.services.distance_calculation import search_nearby_doctors

result = search_nearby_doctors(
    user_latitude=12.9352,
    user_longitude=77.6245,
    radius_km=10,
    specialty="all"
)

print("\nSEARCH DETAILS")
print(result["search_details"])

print("\nSUMMARY")
print(result["summary"])

print("\nNEARBY DOCTORS")

for doctor in result["doctors"]:
    print(
        doctor["doctor_name"],
        "|",
        doctor["specialty"],
        "|",
        doctor["hospital_name"],
        "|",
        doctor["distance_km"],
        "km"
    )
