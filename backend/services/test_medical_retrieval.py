from backend.database.connection import get_db_connection
from pgvector.psycopg2 import register_vector
from backend.services.medical_retrieval import search_medical_knowledge


def test_medical_retrieval():

    # Get an existing embedding from PostgreSQL
    connection = get_db_connection()
    register_vector(connection)

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT embedding
        FROM medical_knowledge
        WHERE source_chunk_id = %s
        """,
        ("6308_1",)
    )

    row = cursor.fetchone()

    cursor.close()
    connection.close()

    if row is None:
        print("Test embedding not found!")
        return

    query_embedding = row[0].to_list()

    # Search for similar medical information
    results = search_medical_knowledge(query_embedding, top_k=5)

    print("\nMedical Retrieval Results")
    print("-" * 50)

    for result in results:
        print("Chunk ID:", result["chunk_id"])
        print("Topic:", result["topic"])
        print("Similarity:", round(result["similarity"], 4))
        print("-" * 50)


if __name__ == "__main__":
    test_medical_retrieval()