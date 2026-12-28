"""Scrape Bangalore Narayana Health hospital and clinic profile pages."""

from __future__ import annotations

import argparse
import csv
import json
import logging
import time
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SITEMAP_URL = "https://www.narayanahealth.org/hospitals-sitemap.xml"
PROFILE_PATH_PREFIX = "/hospitals-clinics/bangalore/"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "bangalore_hospitals_clinics.csv"
DEFAULT_DELAY = 0.25
REQUEST_TIMEOUT = 30
LOGGER = logging.getLogger("scrape_hospitals")

FIELDNAMES = [
    "Hospital Name",
    "Address",
    "Email",
    "Contact",
]


class HospitalProfileParser(HTMLParser):
    _BLOCK_TAGS = {
        "article",
        "br",
        "dd",
        "div",
        "dt",
        "h1",
        "h2",
        "h3",
        "h4",
        "li",
        "p",
        "section",
    }
    _SKIP_TAGS = {"script", "style", "noscript"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.main_depth = 0
        self.skip_depth = 0
        self.capturing_json_ld = False
        self.json_ld_buffer: list[str] = []
        self.json_ld_blocks: list[str] = []
        self.text_parts: list[str] = []
        self.links: list[dict[str, str]] = []
        self.current_link: dict[str, Any] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "script" and (attributes.get("type") or "").lower() == "application/ld+json":
            self.capturing_json_ld = True
            self.json_ld_buffer = []
        if tag == "main":
            self.main_depth += 1
        elif self.main_depth and tag in self._SKIP_TAGS:
            self.skip_depth += 1
        elif self.main_depth and not self.skip_depth:
            if tag in self._BLOCK_TAGS:
                self.text_parts.append("\n")
            elif tag == "a":
                self.current_link = {
                    "href": attributes.get("href") or "",
                    "text": "",
                }

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self.capturing_json_ld:
            self.json_ld_blocks.append("".join(self.json_ld_buffer).strip())
            self.capturing_json_ld = False
            self.json_ld_buffer = []
        if tag == "main" and self.main_depth:
            self.main_depth -= 1
        elif self.main_depth and self.skip_depth and tag in self._SKIP_TAGS:
            self.skip_depth -= 1
        elif self.main_depth and not self.skip_depth:
            if tag in self._BLOCK_TAGS:
                self.text_parts.append("\n")
            elif tag == "a" and self.current_link is not None:
                self.current_link["text"] = " ".join(self.current_link["text"].split())
                self.links.append(self.current_link)
                self.current_link = None

    def handle_data(self, data: str) -> None:
        if self.capturing_json_ld:
            self.json_ld_buffer.append(data)
        if self.main_depth and not self.skip_depth:
            text = " ".join(data.split())
            if text:
                self.text_parts.append(f" {text} ")
                if self.current_link is not None:
                    self.current_link["text"] += f" {text} "

    def profile_text(self) -> str:
        lines = [" ".join(line.split()) for line in "".join(self.text_parts).splitlines()]
        return "\n".join(line for line in lines if line)


def bangalore_profile_urls(sitemap_xml: str) -> list[str]:
    root = ET.fromstring(sitemap_xml)
    urls = []
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] != "loc" or not element.text:
            continue
        url = element.text.strip()
        parsed = urlparse(url)
        if (
            parsed.netloc.lower() in {"www.narayanahealth.org", "narayanahealth.org"}
            and parsed.path.startswith(PROFILE_PATH_PREFIX)
        ):
            urls.append(url)
    return list(dict.fromkeys(urls))


def _json_nodes(value: Any):
    if isinstance(value, dict):
        yield value
        for nested in value.values():
            yield from _json_nodes(nested)
    elif isinstance(value, list):
        for nested in value:
            yield from _json_nodes(nested)


def hospital_schema(json_ld_blocks: list[str], profile_url: str) -> dict[str, Any]:
    candidates = []
    for block in json_ld_blocks:
        try:
            document = json.loads(block)
        except json.JSONDecodeError:
            continue
        for node in _json_nodes(document):
            node_type = node.get("@type", [])
            node_types = {node_type} if isinstance(node_type, str) else set(node_type)
            if node_types.intersection({"Hospital", "MedicalClinic"}):
                candidates.append(node)
    matching = next(
        (node for node in candidates if node.get("url") == profile_url),
        candidates[0] if candidates else {},
    )
    return matching


def _string_value(value: Any) -> str:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        return "; ".join(part for part in (_string_value(item) for item in value) if part)
    return ""


def _address_text(address: Any) -> str:
    if not isinstance(address, dict):
        return _string_value(address)
    parts = []
    for key in ("streetAddress", "addressLocality", "addressRegion", "postalCode", "addressCountry"):
        value = address.get(key)
        if isinstance(value, dict):
            value = value.get("name")
        text = _string_value(value)
        if text and text.casefold() not in " ".join(parts).casefold():
            parts.append(text)
    return ", ".join(parts)


def parse_hospital_profile(profile_url: str, html: str) -> dict[str, str]:
    parser = HospitalProfileParser()
    parser.feed(html)
    profile_details = parser.profile_text()
    if not profile_details:
        raise RuntimeError("The hospital profile did not contain readable main content.")

    schema = hospital_schema(parser.json_ld_blocks, profile_url)
    emails = [
        link["href"].removeprefix("mailto:").split("?")[0]
        for link in parser.links
        if link["href"].lower().startswith("mailto:")
    ]
    phones = [
        link["href"].removeprefix("tel:")
        for link in parser.links
        if link["href"].lower().startswith("tel:")
    ]
    schema_phone = _string_value(schema.get("telephone"))
    if schema_phone.lower().startswith("tel:"):
        schema_phone = schema_phone[4:].strip()

    return {
        "Hospital Name": _string_value(schema.get("name")),
        "Address": _address_text(schema.get("address")),
        "Email": _string_value(schema.get("email")) or "; ".join(dict.fromkeys(emails)),
        "Contact": schema_phone or "; ".join(dict.fromkeys(phones)),
    }


def scrape_hospitals(delay: float = DEFAULT_DELAY) -> list[dict[str, str]]:
    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/131.0 Safari/537.36"
            )
        }
    )
    sitemap_response = session.get(SITEMAP_URL, timeout=REQUEST_TIMEOUT)
    sitemap_response.raise_for_status()
    profile_urls = bangalore_profile_urls(sitemap_response.text)
    if not profile_urls:
        raise RuntimeError("The hospital sitemap returned no Bangalore profile URLs.")

    rows = []
    failures = 0
    for index, profile_url in enumerate(profile_urls, start=1):
        if delay:
            time.sleep(delay)
        try:
            response = session.get(profile_url, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            row = parse_hospital_profile(profile_url, response.text)
        except (requests.RequestException, RuntimeError) as exc:
            failures += 1
            row = {field: "" for field in FIELDNAMES}
            LOGGER.warning("Profile scrape failed for %s: %s", profile_url, exc)
        rows.append(row)
        LOGGER.info(
            "Scraped profile %d of %d: %s.",
            index,
            len(profile_urls),
            row["Hospital Name"] or profile_url,
        )
    LOGGER.info(
        "Finished scraping %d profiles (%d succeeded, %d failed).",
        len(rows),
        len(rows) - failures,
        failures,
    )
    return rows


def write_csv(rows: list[dict[str, str]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--delay",
        type=float,
        default=DEFAULT_DELAY,
        help="Seconds to wait between profile requests (default: 0.25).",
    )
    args = parser.parse_args()
    if args.delay < 0:
        parser.error("--delay must be zero or greater.")

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    rows = scrape_hospitals(delay=args.delay)
    write_csv(rows, args.output)
    LOGGER.info("Saved %d hospital contacts to %s.", len(rows), args.output)


if __name__ == "__main__":
    main()
