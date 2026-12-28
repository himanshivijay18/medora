"""Enrich the saved Bangalore doctor listing with live profile-page details."""

from __future__ import annotations

import argparse
import csv
import logging
import time
from html.parser import HTMLParser
from pathlib import Path

import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / "data" / "bangalore_doctors_scraped.csv"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "bangalore_doctors_profile_details.csv"
DEFAULT_DELAY = 0.25
REQUEST_TIMEOUT = 30
PROFILE_REASON = "hidden_locations"
PROFILE_DETAILS_FIELD = "Profile Details"
LOGGER = logging.getLogger("scrape_doctor_profiles")


class MainTextParser(HTMLParser):
    _BLOCK_TAGS = {
        "article",
        "br",
        "div",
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
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "main":
            self.main_depth += 1
        elif self.main_depth and tag in self._SKIP_TAGS:
            self.skip_depth += 1
        elif self.main_depth and not self.skip_depth and tag in self._BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag == "main" and self.main_depth:
            self.main_depth -= 1
        elif self.main_depth and self.skip_depth and tag in self._SKIP_TAGS:
            self.skip_depth -= 1
        elif self.main_depth and not self.skip_depth and tag in self._BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self.main_depth and not self.skip_depth:
            text = " ".join(data.split())
            if text:
                self.parts.append(f" {text} ")


def profile_details_from_html(html: str) -> str:
    parser = MainTextParser()
    parser.feed(html)
    lines = [" ".join(line.split()) for line in "".join(parser.parts).splitlines()]
    details = "\n".join(line for line in lines if line)
    if not details:
        raise RuntimeError("The profile page did not contain readable main content.")
    return details


def needs_profile(row: dict[str, str]) -> bool:
    try:
        hidden_count = int(row.get("Hidden Location Count (+N)", "0") or "0")
    except ValueError as exc:
        raise ValueError(
            f"Invalid hidden-location count for {row.get('Doctor Name', 'unknown doctor')}."
        ) from exc
    return hidden_count > 0 or row.get("Profile Check Reason") == PROFILE_REASON


def fetch_profile_details(
    session: requests.Session,
    profile_url: str,
    timeout: int = REQUEST_TIMEOUT,
) -> str:
    response = session.get(profile_url, timeout=timeout)
    response.raise_for_status()
    return profile_details_from_html(response.text)


def enrich_rows(
    rows: list[dict[str, str]],
    session: requests.Session,
    delay: float = DEFAULT_DELAY,
) -> list[dict[str, str]]:
    profile_rows = [row for row in rows if needs_profile(row)]
    for index, row in enumerate(profile_rows, start=1):
        profile_url = row.get("Profile URL", "").strip()
        try:
            if not profile_url:
                raise RuntimeError("No profile URL is present in the listing export.")
            if delay:
                time.sleep(delay)
            row[PROFILE_DETAILS_FIELD] = fetch_profile_details(session, profile_url)
            row["Profile Scrape Status"] = "success"
            row["Profile Error"] = ""
        except (requests.RequestException, RuntimeError) as exc:
            row[PROFILE_DETAILS_FIELD] = ""
            row["Profile Scrape Status"] = "error"
            row["Profile Error"] = f"{type(exc).__name__}: {exc}"
            LOGGER.warning("Profile scrape failed for %s: %s", row.get("Doctor Name"), exc)
        LOGGER.info(
            "Checked profile %d of %d: %s (%s).",
            index,
            len(profile_rows),
            row.get("Doctor Name", "unknown doctor"),
            row.get("Profile Scrape Status", "unknown"),
        )
    return rows


def load_rows(input_path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with input_path.open("r", encoding="utf-8-sig", newline="") as input_file:
        reader = csv.DictReader(input_file)
        fieldnames = reader.fieldnames or []
        required_fields = {
            "Doctor Name",
            "Hidden Location Count (+N)",
            "Profile Check Reason",
            "Profile URL",
            "Profile Scrape Status",
            "Profile Error",
        }
        missing = sorted(required_fields.difference(fieldnames))
        if missing:
            raise ValueError(f"Input CSV is missing required columns: {', '.join(missing)}")
        rows = [dict(row) for row in reader]
    if not rows:
        raise ValueError(f"Input CSV contains no doctor rows: {input_path}")
    if PROFILE_DETAILS_FIELD not in fieldnames:
        fieldnames.append(PROFILE_DETAILS_FIELD)
    return rows, fieldnames


def write_rows(rows: list[dict[str, str]], fieldnames: list[str], output_path: Path) -> None:
    with output_path.open("w", encoding="utf-8-sig", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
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
    if args.input.resolve() == args.output.resolve():
        parser.error("Input and output paths must be different to preserve the listing export.")

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    rows, fieldnames = load_rows(args.input)
    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/131.0 Safari/537.36"
            )
        }
    )
    enriched_rows = enrich_rows(rows, session, delay=args.delay)
    write_rows(enriched_rows, fieldnames, args.output)
    successes = sum(
        1 for row in enriched_rows if needs_profile(row) and row["Profile Scrape Status"] == "success"
    )
    failures = sum(
        1 for row in enriched_rows if needs_profile(row) and row["Profile Scrape Status"] == "error"
    )
    LOGGER.info(
        "Saved %d doctor rows to %s (%d profiles succeeded, %d failed).",
        len(enriched_rows),
        args.output,
        successes,
        failures,
    )


if __name__ == "__main__":
    main()
