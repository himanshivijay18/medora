
import json

INPUT_FILE = "data/medical_sources/medlineplus_english_topics.json"
OUTPUT_FILE = "data/medical_sources/medlineplus_chunks_test.json"

MIN_CHUNK_SIZE = 500
MAX_CHUNK_SIZE = 800


def split_into_sections(summary):

    lines = summary.splitlines()

    sections = []
    current_section = []
    attach_next = False

    for line in lines:

        line = line.strip()

        if not line:
            continue

        is_bullet = line.startswith("- ")

        if not current_section:
            current_section.append(line)

        elif attach_next:
            current_section.append(line)

        elif is_bullet:
            current_section.append(line)

        else:
            sections.append("\n".join(current_section))
            current_section = [line]

        # A colon indicates that the text introduces
        # information that should follow it.
        attach_next = line.endswith(":")

    if current_section:
        sections.append("\n".join(current_section))

    return sections


def create_chunks(sections, topic):

    chunks = []
    current_content = []

    for section in sections:

        current_length = sum(
            len(part) for part in current_content
        )

        section_length = len(section)

        if (
            current_content
            and current_length + section_length > MAX_CHUNK_SIZE
        ):

            chunks.append("\n\n".join(current_content))
            current_content = []

        current_content.append(section)

        current_length = sum(
            len(part) for part in current_content
        )

        if current_length >= MIN_CHUNK_SIZE:

            chunks.append("\n\n".join(current_content))
            current_content = []

    if current_content:

        remaining = "\n\n".join(current_content)

        if chunks and len(remaining) < MIN_CHUNK_SIZE:
            chunks[-1] += "\n\n" + remaining
        else:
            chunks.append(remaining)

    final_chunks = []

    for i, content in enumerate(chunks, start=1):

        final_content = (
            f"Topic: {topic['title']}\n"
            f"Topic ID: {topic['id']}\n"
            f"Source: {topic['source']}\n"
            f"Source URL: {topic['url']}\n\n"
            f"Medical Guidance:\n{content}"
        )

        final_chunks.append({
            "chunk_id": f"{topic['id']}_{i}",
            "topic_id": topic["id"],
            "topic": topic["title"],
            "source": topic["source"],
            "source_url": topic["url"],
            "content": final_content
        })

    return final_chunks


with open(INPUT_FILE, "r", encoding="utf-8") as file:
    topics = json.load(file)


all_chunks = []

for topic in topics:

    sections = split_into_sections(topic["summary"])

    topic_chunks = create_chunks(sections, topic)

    all_chunks.extend(topic_chunks)


with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(all_chunks, file, indent=4, ensure_ascii=False)


print("Chunking completed!")
print("Total medical topics:", len(topics))
print("Total chunks created:", len(all_chunks))
print("Output file:", OUTPUT_FILE)
