
import os
import json
import psycopg2
from google import genai
from pgvector.psycopg2 import register_vector

# Connect to Gemini
client = genai.Client(
    api_key=os.getenv("GOOGLE_API_KEY")
)

# Load medical chunks
with open(
    "data/medical_sources/medlineplus_chunks_test.json",
    "r",
    encoding="utf-8"
) as file:
    chunks = json.load(file)

# Select the first chunk
chunk = chunks[0]

# Generate its embedding
response = client.models.embed_content(
    model="gemini-embedding-001",
    contents=chunk["content"]
)

embedding = response.embeddings[0].values

# Connect to PostgreSQL
conn = psycopg2.connect(
    host="localhost",
    database="medora_db",
    user="postgres",
    password=os.getenv("MEDORA_DB_PASSWORD"),
    port=5432
)

register_vector(conn)

cur = conn.cursor()

# Insert the chunk and embedding
cur.execute(
    """
    INSERT INTO medical_knowledge
    (content, source, topic, embedding)
    VALUES (%s, %s, %s, %s)
    """,
    (
        chunk["content"],
        chunk["source"],
        chunk["topic"],
        embedding
    )
)

conn.commit()

print("Test chunk inserted successfully!")
print("Topic:", chunk["topic"])
print("Embedding dimensions:", len(embedding))

cur.close()
conn.close()
