
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
import json

# Input XML file
input_file = "data/medical_sources/mplus_topics_2026-12-30.xml"

# Output JSON file
output_file = "data/medical_sources/medlineplus_english_topics.json"


def clean_html(html_content):
    soup = BeautifulSoup(html_content or "", "html.parser")

    parts = []

    # Extract paragraphs and list items separately
    for element in soup.find_all(["p", "li"]):
        text = element.get_text(" ", strip=True)

        if text:
            if element.name == "li":
                parts.append("- " + text)
            else:
                parts.append(text)

    # Fallback if no paragraphs or list items exist
    if not parts:
        return soup.get_text(" ", strip=True)

    return "\n\n".join(parts)


# Parse XML
tree = ET.parse(input_file)
root = tree.getroot()

english_topics = []

for topic in root.findall("health-topic"):

    # Only English topics
    if topic.get("language") != "English":
        continue

    # Extract alternative names
    synonyms = [
        item.text.strip()
        for item in topic.findall("also-called")
        if item.text
    ]

    # Extract summary
    summary_element = topic.find("full-summary")

    summary = ""

    if summary_element is not None:
        summary = clean_html(summary_element.text)

    # Extract related topics
    related_topics = [
        item.text.strip()
        for item in topic.findall("related-topic")
        if item.text
    ]

    # Extract groups
    groups = [
        item.text.strip()
        for item in topic.findall("group")
        if item.text
    ]

    # Extract MeSH headings
    mesh_headings = [
        item.text.strip()
        for item in topic.findall(".//mesh-heading/descriptor")
        if item.text
    ]

    # Create structured record
    record = {
        "id": topic.get("id"),
        "title": topic.get("title"),
        "url": topic.get("url"),
        "language": topic.get("language"),
        "date_created": topic.get("date-created"),
        "description": topic.get("meta-desc"),
        "also_called": synonyms,
        "summary": summary,
        "related_topics": related_topics,
        "groups": groups,
        "mesh_headings": mesh_headings,
        "source": "MedlinePlus, National Library of Medicine"
    }

    english_topics.append(record)


# Save records as JSON
with open(output_file, "w", encoding="utf-8") as file:
    json.dump(
        english_topics,
        file,
        indent=4,
        ensure_ascii=False
    )


print("Extraction completed!")
print("Total English topics:", len(english_topics))
print("Output file:", output_file)
