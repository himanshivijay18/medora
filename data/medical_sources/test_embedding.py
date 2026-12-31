
import os
import json
from google import genai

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

# Select only the first chunk
text = chunks[0]["content"]

# Generate embedding
response = client.models.embed_content(
    model="gemini-embedding-001",
    contents=text
)

embedding = response.embeddings[0].values

print("Embedding generated successfully!")
print("Chunk ID:", chunks[0]["chunk_id"])
print("Embedding dimensions:", len(embedding))
print("First 10 values:", embedding[:10])
