
import os
import json
import time
import re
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
BATCH_DELAY = 8

MAX_RETRIES = 4
RETRY_DELAY = 5

EXPECTED_DIMENSIONS = 3072

# Never automatically wait longer than this.
MAX_AUTOMATIC_WAIT_SECONDS = 120


# ==========================================
# CUSTOM EXCEPTION
# ==========================================

class DailyQuotaExceeded(Exception):
    pass


# ==========================================
# DETECT DAILY QUOTA ERRORS
# ==========================================

def is_daily_quota_error(error):

    error_text = str(error).lower()

    # Remove spaces, underscores and hyphens
    normalized = re.sub(r"[\s_\-]", "", error_text)

    daily_indicators = [
        "embedcontentfreetierrequests",
        "embedcontentrequestsperday",
        "requestsperday",
        "perday",
        "per_day"
    ]

    description_indicators = [
        "requests per day limit exceeded",
        "daily quota",
        "daily limit"
    ]

    if any(item in normalized for item in daily_indicators):
        return True

    if any(item in error_text for item in description_indicators):
        return True

    return False


# ==========================================
# CALCULATE RETRY WAIT
# ==========================================

def get_retry_wait(error, attempt):

    error_text = str(error)

    match = re.search(
        r"retryDelay['\"]?\s*:\s*['\"]?([0-9.]+)s",
        error_text,
        re.IGNORECASE
    )

    if not match:
        match = re.search(
            r"retry in ([0-9.]+)s",
            error_text,
            re.IGNORECASE
        )

    if match:
        return float(match.group(1)) + 5

    if "429" in error_text or "RESOURCE_EXHAUSTED" in error_text:
        return 65

    return RETRY_DELAY * (2 ** (attempt - 1))


# ==========================================
# LOAD MEDICAL CHUNKS
# ==========================================

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    chunks = json.load(file)

if not chunks:
    raise ValueError("No medical chunks found.")

print("Total medical chunks:", len(chunks))


# ==========================================
# VALIDATE CHUNKS
# ==========================================

required_fields = ["chunk_id", "content", "source", "topic"]

for index, chunk in enumerate(chunks):

    for field in required_fields:
        if not chunk.get(field):
            raise ValueError(
                f"Missing {field} at chunk index {index}"
            )

    if len(chunk["content"]) > 8000:
        raise ValueError(
            f"Chunk {chunk['chunk_id']} is unexpectedly large."
        )


# ==========================================
# LOAD PREVIOUS FAILURE LOG
# ==========================================

failed_chunks = {}

if os.path.exists(FAILED_FILE):

    with open(FAILED_FILE, "r", encoding="utf-8") as file:
        previous_failures = json.load(file)

    if not isinstance(previous_failures, list):
        raise ValueError("Invalid failed_chunks.json format.")

    for item in previous_failures:

        if "chunk_id" in item:
            failed_chunks[item["chunk_id"]] = item


def save_failed_chunks():

    with open(FAILED_FILE, "w", encoding="utf-8") as file:
        json.dump(
            list(failed_chunks.values()),
            file,
            indent=4,
            ensure_ascii=False
        )


# ==========================================
# INITIALIZE GEMINI
# ==========================================

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError("GOOGLE_API_KEY is not configured.")

client = genai.Client(api_key=api_key)


# ==========================================
# DATABASE CONNECTION
# ==========================================

db_password = os.getenv("MEDORA_DB_PASSWORD")

if not db_password:
    raise ValueError("MEDORA_DB_PASSWORD is not configured.")

conn = None
cur = None

total_inserted = 0
total_skipped = 0
total_failed_this_run = 0

daily_quota_exhausted = False

initially_embedded = 0
existing_ids = set()


try:

    conn = psycopg2.connect(
        host="localhost",
        database="medora_db",
        user="postgres",
        password=db_password,
        port=5432
    )

    register_vector(conn)
    cur = conn.cursor()

    print("\nPostgreSQL connected successfully!")

    # --------------------------------------
    # FIND ALREADY EMBEDDED CHUNKS
    # --------------------------------------

    all_chunk_ids = [
        chunk["chunk_id"] for chunk in chunks
    ]

    cur.execute(
        """
        SELECT source_chunk_id
        FROM medical_knowledge
        WHERE source_chunk_id = ANY(%s)
        """,
        (all_chunk_ids,)
    )

    existing_ids = {
        row[0] for row in cur.fetchall()
    }

    initially_embedded = len(existing_ids)

    # Remove failures for chunks already present in the DB
    for chunk_id in existing_ids:
        failed_chunks.pop(chunk_id, None)

    save_failed_chunks()

    print("\n========== INITIAL PROGRESS ==========")
    print("Already embedded:", initially_embedded)
    print("Remaining:", len(chunks) - initially_embedded)
    print("Previous failures:", len(failed_chunks))
    print("======================================")

    # --------------------------------------
    # PROCESS BATCHES
    # --------------------------------------

    total_batches = (
        len(chunks) + BATCH_SIZE - 1
    ) // BATCH_SIZE

    for start in range(0, len(chunks), BATCH_SIZE):

        batch = chunks[start:start + BATCH_SIZE]

        batch_number = (start // BATCH_SIZE) + 1

        print(
            f"\nProcessing batch {batch_number}/{total_batches}"
        )

        new_chunks = [
            chunk for chunk in batch
            if chunk["chunk_id"] not in existing_ids
        ]

        skipped = len(batch) - len(new_chunks)
        total_skipped += skipped

        if not new_chunks:
            print("All chunks already exist. Skipping.")
            continue

        print("New chunks to process:", len(new_chunks))

        embeddings = None

        # ----------------------------------
        # GENERATE EMBEDDINGS
        # ----------------------------------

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
                    raise ValueError("Embedding count mismatch.")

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

                # First check the actual quota error
                if is_daily_quota_error(error):

                    raise DailyQuotaExceeded(
                        "Gemini daily embedding quota exhausted."
                    ) from error

                wait_time = get_retry_wait(error, attempt)

                # Second safety mechanism:
                # Never sleep for a long period automatically.
                if wait_time > MAX_AUTOMATIC_WAIT_SECONDS:

                    raise DailyQuotaExceeded(
                        f"Google requested a wait of "
                        f"{wait_time:.1f} seconds. "
                        f"Stopping safely."
                    ) from error

                if attempt < MAX_RETRIES:

                    print(
                        f"Waiting {wait_time:.1f} seconds before retry..."
                    )

                    time.sleep(wait_time)

        # ----------------------------------
        # HANDLE DAILY QUOTA
        # ----------------------------------

        # ----------------------------------
        # HANDLE EMBEDDING FAILURE
        # ----------------------------------

        if embeddings is None:

            for chunk in new_chunks:

                failed_chunks[chunk["chunk_id"]] = {
                    "chunk_id": chunk["chunk_id"],
                    "topic": chunk["topic"],
                    "error": "Embedding generation failed after retries"
                }

            total_failed_this_run += len(new_chunks)

            save_failed_chunks()

            print("Batch failed. Moving to next batch.")

        else:

            # ----------------------------------
            # INSERT INTO DATABASE
            # ----------------------------------

            inserted_ids = []
            skipped_ids = []

            try:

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
                        inserted_ids.append(chunk["chunk_id"])
                    else:
                        skipped_ids.append(chunk["chunk_id"])

                conn.commit()

                # Update tracking only after successful commit
                existing_ids.update(inserted_ids)
                existing_ids.update(skipped_ids)

                total_inserted += len(inserted_ids)

                for chunk in new_chunks:
                    failed_chunks.pop(chunk["chunk_id"], None)

                print(
                    "Inserted this batch:",
                    len(inserted_ids)
                )

            except Exception as error:

                conn.rollback()

                print("Database insertion failed:", error)

                for chunk in new_chunks:

                    failed_chunks[chunk["chunk_id"]] = {
                        "chunk_id": chunk["chunk_id"],
                        "topic": chunk["topic"],
                        "error": str(error)
                    }

                total_failed_this_run += len(new_chunks)

            save_failed_chunks()

        # ----------------------------------
        # SHOW PROGRESS
        # ----------------------------------

        print("\n---------- PROGRESS ----------")
        print("Inserted this run:", total_inserted)
        print("Skipped this run:", total_skipped)
        print("Failed this run:", total_failed_this_run)
        print("Total embedded:", len(existing_ids))
        print("Remaining:", len(chunks) - len(existing_ids))
        print("------------------------------")

        if batch_number < total_batches:

            print(
                f"Waiting {BATCH_DELAY} seconds before next batch..."
            )

            time.sleep(BATCH_DELAY)


except DailyQuotaExceeded as error:

    daily_quota_exhausted = True

    print("\n========== SAFE STOP ==========")
    print(error)
    print("No further Gemini requests will be sent.")
    print("Run again after the quota resets.")
    print("===============================")


finally:

    save_failed_chunks()

    if cur:
        cur.close()

    if conn:
        conn.close()


# ==========================================
# FINAL SUMMARY
# ==========================================

print("\n========== IMPORT SUMMARY ==========")

print("Total chunks:", len(chunks))
print("Embedded at start:", initially_embedded)
print("Inserted this run:", total_inserted)
print("Skipped this run:", total_skipped)
print("Failed this run:", total_failed_this_run)
print("Total embedded now:", len(existing_ids))
print("Remaining chunks:", len(chunks) - len(existing_ids))

if daily_quota_exhausted:

    print("\nStopped safely due to quota or long retry request.")

elif failed_chunks:

    print("\nSome chunks need attention.")
    print("Check failed_chunks.json.")

else:

    print("\nAll chunks processed successfully!")

print("====================================")
