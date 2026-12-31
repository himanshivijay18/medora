
import json

file_path = "data/medical_sources/medlineplus_chunks_test.json"

with open(file_path, "r", encoding="utf-8") as file:
    chunks = json.load(file)

incomplete_chunks = []

for chunk in chunks:

    content = chunk["content"]

    medical_text = content.split("Medical Guidance:\n", 1)[-1].strip()

    if medical_text.endswith((":", ",", ";")):
        incomplete_chunks.append(chunk)

print("Total chunks:", len(chunks))
print("Potentially incomplete chunks:", len(incomplete_chunks))

for chunk in incomplete_chunks[:10]:

    print("\n" + "=" * 60)
    print("Chunk ID:", chunk["chunk_id"])
    print("Topic:", chunk["topic"])
    print("Content:")
    print(chunk["content"])
