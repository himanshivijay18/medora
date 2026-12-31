
import json
import re
from collections import defaultdict

INPUT_FILE = "data/medical_sources/medlineplus_english_topics.json"
CHUNKS_FILE = "data/medical_sources/medlineplus_chunks_test.json"


def normalize(text):
    text = re.sub(r"\s+", " ", text)
    return text.strip()


with open(INPUT_FILE, "r", encoding="utf-8") as file:
    topics = json.load(file)

with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    chunks = json.load(file)


chunks_by_topic = defaultdict(list)

for chunk in chunks:
    medical_text = chunk["content"].split(
        "Medical Guidance:\n", 1
    )[-1]

    chunks_by_topic[chunk["topic_id"]].append(medical_text)


missing_topics = []
missing_text = []

for topic in topics:

    topic_id = topic["id"]

    original = normalize(topic["summary"])

    generated = normalize(
        " ".join(chunks_by_topic[topic_id])
    )

    if topic_id not in chunks_by_topic:
        missing_topics.append(topic_id)
        continue

    if original != generated:
        missing_text.append(topic_id)


print("Original topics:", len(topics))
print("Generated chunks:", len(chunks))
print("Topics missing chunks:", len(missing_topics))
print("Topics with text differences:", len(missing_text))

if missing_topics:
    print("Missing topic IDs:", missing_topics[:10])

if missing_text:
    print("Topics with differences:", missing_text[:10])
