
from pgvector.psycopg2 import register_vector
from backend.database.connection import get_db_connection


def search_medical_knowledge(query_embedding, top_k=5):
    """
    Search medical knowledge using vector similarity.
    """

    if hasattr(query_embedding, "to_list"):
        query_embedding = query_embedding.to_list()

    if len(query_embedding) != 3072:
        raise ValueError("Query embedding must contain 3072 dimensions.")

    if not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20.")

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        register_vector(connection)

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                source_chunk_id,
                topic,
                content,
                source,
                1 - (embedding <=> %s::vector) AS similarity
            FROM medical_knowledge
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> %s::vector
            LIMIT %s
            """,
            (query_embedding, query_embedding, top_k)
        )

        rows = cursor.fetchall()

        results = []

        for row in rows:
            results.append({
                "chunk_id": row[0],
                "topic": row[1],
                "content": row[2],
                "source": row[3],
                "similarity": float(row[4])
            })

        return results

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()
