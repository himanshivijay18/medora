
import xml.etree.ElementTree as ET

file_path = "data/medical_sources/mplus_topics_2026-12-30.xml"

tree = ET.parse(file_path)
root = tree.getroot()

total_topics = 0
english_topics = 0

for topic in root.findall("health-topic"):
    total_topics += 1

    if topic.get("language") == "English":
        english_topics += 1

print("Total health topics:", total_topics)
print("English health topics:", english_topics)
