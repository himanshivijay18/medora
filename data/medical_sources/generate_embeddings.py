
import os
import json
import time
import psycopg2

from google import genai
from google.genai import types
from pgvector.psycopg2 import register_vector


# ==========================================
# CONFIGURATION
# ==========================================

INPUT_FILE = "data/medical_sources/medlineplus_chunks_test.json"
FAILED_FILE = "data/medical_sources/failed_chunks.json"

MODEL_NAME = "gemini-embedding-001"

BATCH_SIZE = 10

MAX_RETRIES = 4
RETRY_DELAY = 5
BATCH_DELAY = 2

EXPECTED_DIMENSIONS = 3072


# ==========================================
# INITIALIZE GEMINI
# ==========================================

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError("GOOGLE_API_KEY is not configured.")

client = genai.Client(api_key=api_key)


# ==========================================
# LOAD MEDICAL CHUNKS
# ==========================================

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    chunks = json.load(file)

if not chunks:
    raise ValueError("No medical chunks found.")

print("Total medical chunks:", len(chunks))


# ==========================================
# VALIDATE CHUNK DATA
# ==========================================

required_fields = [
    "chunk_id",
    "content",
    "source",
    "topic"
]

for index, chunk in enumerate(chunks):

    for field in required_fields:

        if not chunk.get(field):
            raise ValueError(
                f"Missing {field} in chunk at index {index}"
            )

    if len(chunk["content"]) > 8000:
        raise ValueError(
            f"Chunk {chunk['chunk_id']} is unexpectedly large."
        )


# ==========================================
# DATABASE CONNECTION
# ==========================================

db_password = os.getenv("MEDORA_DB_PASSWORD")

if not db_password:
    raise ValueError("MEDORA_DB_PASSWORD is not configured.")

conn = psycopg2.connect(
    host="localhost",
    database="medora_db",
    user="postgres",
    password=db_password,
    port=5432
)

register_vector(conn)

cur = conn.cursor()

print("PostgreSQL connected successfully!")


# ==========================================
# TRACKING
# ==========================================

total_inserted = 0
total_skipped = 0
failed_chunks = []

total_batches = (
    len(chunks) + BATCH_SIZE - 1
) // BATCH_SIZE


# ==========================================
# SAVE FAILURE LOG
# ==========================================

def save_failed_chunks():

    with open(FAILED_FILE, "w", encoding="utf-8") as file:

        json.dump(
            failed_chunks,
            file,
            indent=4,
            ensure_ascii=False
        )


# ==========================================
# PROCESS BATCHES
# ==========================================

try:

    for start in range(0, len(chunks), BATCH_SIZE):

        batch = chunks[start:start + BATCH_SIZE]

        batch_number = (start // BATCH_SIZE) + 1

        print(
            f"\nProcessing batch "
            f"{batch_number}/{total_batches}"
        )

        # ----------------------------------
        # CHECK EXISTING DATABASE RECORDS
        # ----------------------------------

        batch_ids = [
            chunk["chunk_id"] for chunk in batch
        ]

        cur.execute(
            """
            SELECT source_chunk_id
            FROM medical_knowledge
            WHERE source_chunk_id = ANY(%s)
            """,
            (batch_ids,)
        )

        existing_ids = {
            row[0] for row in cur.fetchall()
        }

        new_chunks = [
            chunk for chunk in batch
            if chunk["chunk_id"] not in existing_ids
        ]

        skipped = len(batch) - len(new_chunks)

        total_skipped += skipped

        if not new_chunks:

            print("All chunks already exist. Skipping.")

            continue

        # ----------------------------------
        # GENERATE DOCUMENT EMBEDDINGS
        # ----------------------------------

        embeddings = None

        for attempt in range(1, MAX_RETRIES + 1):

            try:

                texts = [
                    chunk["content"]
                    for chunk in new_chunks
                ]

                response = client.models.embed_content(
                    model=MODEL_NAME,
                    contents=texts,
                    config=types.EmbedContentConfig(
                        task_type="RETRIEVAL_DOCUMENT",
                        output_dimensionality=EXPECTED_DIMENSIONS
                    )
                )

                if (
                    response.embeddings is None
                    or len(response.embeddings) != len(new_chunks)
                ):
                    raise ValueError(
                        "Embedding count mismatch."
                    )

                embeddings = [
                    item.values
                    for item in response.embeddings
                ]

                if any(
                    vector is None
                    or len(vector) != EXPECTED_DIMENSIONS
                    for vector in embeddings
                ):
                    raise ValueError(
                        "Unexpected embedding dimensions."
                    )

                break

            except Exception as error:

                print(
                    f"Attempt {attempt}/{MAX_RETRIES} failed:",
                    error
                )

                if attempt < MAX_RETRIES:

                    wait_time = RETRY_DELAY * (2 ** (attempt - 1))

                    print(
                        f"Retrying after {wait_time} seconds..."
                    )

                    time.sleep(wait_time)

        # ----------------------------------
        # HANDLE EMBEDDING FAILURE
        # ----------------------------------

        if embeddings is None:

            for chunk in new_chunks:

                failed_chunks.append({
                    "chunk_id": chunk["chunk_id"],
                    "topic": chunk["topic"],
                    "error": "Embedding generation failed after retries"
                })

            save_failed_chunks()

            print("Batch failed. Failure log saved.")

            continue

        # ----------------------------------
        # INSERT INTO POSTGRESQL
        # ----------------------------------

        try:

            inserted_this_batch = 0

            for chunk, embedding in zip(
                new_chunks,
                embeddings
            ):

                cur.execute(
                    """
                    INSERT INTO medical_knowledge
                    (
                        source_chunk_id,
                        content,
                        source,
                        topic,
                        embedding
                    )
                    VALUES (%s, %s, %s, %s, %s)

                    ON CONFLICT (source_chunk_id)
                    WHERE source_chunk_id IS NOT NULL
                    DO NOTHING
                    """,
                    (
                        chunk["chunk_id"],
                        chunk["content"],
                        chunk["source"],
                        chunk["topic"],
                        embedding
                    )
                )

                if cur.rowcount == 1:
                    inserted_this_batch += 1

            conn.commit()

            total_inserted += inserted_this_batch

            print(
                "Inserted this batch:",
                inserted_this_batch
            )

        except Exception as error:

            conn.rollback()

            print("Database insertion failed:", error)

            for chunk in new_chunks:

                failed_chunks.append({
                    "chunk_id": chunk["chunk_id"],
                    "topic": chunk["topic"],
                    "error": str(error)
                })

            save_failed_chunks()

        # ----------------------------------
        # SAVE PROGRESS
        # ----------------------------------

        print("Total inserted so far:", total_inserted)
        print("Total skipped so far:", total_skipped)

        save_failed_chunks()

        if batch_number < total_batches:
            time.sleep(BATCH_DELAY)

finally:

    cur.close()
    conn.close()


# ==========================================
# FINAL SUMMARY
# ==========================================

print("\n========== IMPORT SUMMARY ==========")

print("Total chunks:", len(chunks))
print("Successfully inserted:", total_inserted)
print("Skipped:", total_skipped)
print("Failed:", len(failed_chunks))

print("====================================")

if failed_chunks:

    print(
        "Check failed_chunks.json "
        "for chunks requiring attention."
    )

else:

    print("All chunks processed successfully!")
