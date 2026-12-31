
import os
import json
from google import genai

client = genai.Client(
    api_key=os.getenv("GOOGLE_API_KEY")
)

with open(
    "data/medical_sources/medlineplus_chunks_test.json",
    "r",
    encoding="utf-8"
) as file:
    chunks = json.load(file)

# Select the first 3 chunks
test_chunks = chunks[:3]

# Extract their text
texts = [chunk["content"] for chunk in test_chunks]

# Generate embeddings in one API request
response = client.models.embed_content(
    model="gemini-embedding-001",
    contents=texts
)

embeddings = response.embeddings

print("Batch embedding successful!")
print("Chunks sent:", len(test_chunks))
print("Embeddings received:", len(embeddings))

for chunk, embedding in zip(test_chunks, embeddings):
    print(
        chunk["chunk_id"],
        "->",
        len(embedding.values),
        "dimensions"
    )
