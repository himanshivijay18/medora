
import json

file_path = "data/medical_sources/medlineplus_english_topics.json"

with open(file_path, "r", encoding="utf-8") as file:
    topics = json.load(file)

topic = next(t for t in topics if t["id"] == "3077")

text = topic["summary"]

paragraphs = text.split("\n\n")

chunks = []
current_chunk = ""

for paragraph in paragraphs:
    paragraph = paragraph.strip()

    if not paragraph:
        continue

    if current_chunk:
        current_chunk += "\n\n" + paragraph
    else:
        current_chunk = paragraph

    if len(current_chunk) >= 500:
        chunks.append(current_chunk)
        current_chunk = ""

if current_chunk:
    chunks.append(current_chunk)

for i, chunk in enumerate(chunks, start=1):

    chunk_content = f"""
Topic: {topic["title"]}
Topic ID: {topic["id"]}
Source: {topic["source"]}
Source URL: {topic["url"]}

Medical Guidance:
{chunk}
"""

    print(f"\nChunk {i}:")
    print(chunk_content.strip())
    print(f"Characters: {len(chunk_content)}")
