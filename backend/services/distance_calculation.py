
from backend.database.connection import get_db_connection


def search_nearby_doctors(
    user_latitude,
    user_longitude,
    radius_km,
    specialty="all"
):

    if not specialty or specialty.strip().lower() == "all":
        specialty = "all"
    else:
        specialty = specialty.strip()

    specialty_pattern = f"%{specialty}%"

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        query = """
        WITH hospital_distances AS (
            SELECT
                h.hospital_id,
                h.hospital_name,
                h.address,
                h.latitude,
                h.longitude,

                6371 * 2 * ASIN(
                    SQRT(
                        LEAST(1.0,
                            POWER(SIN(RADIANS(h.latitude - %s) / 2), 2)
                            +
                            COS(RADIANS(%s))
                            * COS(RADIANS(h.latitude))
                            * POWER(SIN(RADIANS(h.longitude - %s) / 2), 2)
                        )
                    )
                ) AS distance_km

            FROM hospitals h

            WHERE h.latitude IS NOT NULL
              AND h.longitude IS NOT NULL
        )

        SELECT
            d.doctor_id,
            d.doctor_name,
            d.specialty,
            d.qualification,
            d.designation,

            hd.hospital_id,
            hd.hospital_name,
            hd.address,

            ROUND(hd.distance_km::numeric, 2) AS distance_km

        FROM hospital_distances hd

        JOIN doctor_hospitals dh
            ON hd.hospital_id = dh.hospital_id

        JOIN doctors d
            ON dh.doctor_id = d.doctor_id

        WHERE hd.distance_km <= %s
          AND (%s = 'all' OR d.specialty ILIKE %s)

        ORDER BY
            hd.distance_km ASC,
            d.doctor_name ASC;
        """

        cursor.execute(
            query,
            (
                user_latitude,
                user_latitude,
                user_longitude,
                radius_km,
                specialty,
                specialty_pattern
            )
        )

        doctors = cursor.fetchall()

        doctors_data = []
        unique_doctors = set()

        for doctor in doctors:

            doctor_data = {
                "doctor_id": doctor[0],
                "doctor_name": doctor[1],
                "specialty": doctor[2],
                "qualification": doctor[3],
                "designation": doctor[4],
                "hospital_id": doctor[5],
                "hospital_name": doctor[6],
                "address": doctor[7],
                "distance_km": float(doctor[8])
            }

            doctors_data.append(doctor_data)

            unique_doctors.add(doctor[0])

        result = {
            "search_details": {
                "user_latitude": user_latitude,
                "user_longitude": user_longitude,
                "radius_km": radius_km,
                "specialty": specialty
            },

            "summary": {
                "total_records": len(doctors_data),
                "unique_doctors": len(unique_doctors)
            },

            "doctors": doctors_data
        }

        return result

    finally:
        cursor.close()
        conn.close()
