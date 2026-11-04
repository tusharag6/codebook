#!/usr/bin/env python3
"""
Master Flashcard Generation Script.
Extracts and generates in-depth Anki flashcards (.apkg and .tsv) from all web tech notes.
"""

import os
import sys
import zlib
import re
from pathlib import Path

# Add script directory to sys.path
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import genanki
from anki_generator import (
    ALL_CARDS,
    create_web_tech_model,
)

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "anki"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def deterministic_deck_id(deck_name: str) -> int:
    """Generate a stable positive 31-bit integer ID from deck name."""
    return zlib.crc32(deck_name.encode("utf-8")) & 0x7FFFFFFF

def clean_html_for_tsv(text: str) -> str:
    """Clean HTML string to sit cleanly on a single line in TSV."""
    # Replace tabs with spaces
    text = text.replace("\t", " ")
    # Replace newlines with single space, collapsing multiple whitespaces
    text = re.sub(r"\s*\n\s*", " ", text)
    return text.strip()

def main():
    print("=" * 60)
    print("  Web Technology Anki Flashcard Generator")
    print("=" * 60)

    model = create_web_tech_model()
    decks = {}
    deck_card_counts = {}
    domain_card_counts = {}

    all_cards_flat = []

    for domain, cards in ALL_CARDS.items():
        domain_card_counts[domain] = len(cards)
        print(f"\nProcessing {domain.upper()} ({len(cards)} cards)...")

        for card in cards:
            deck_name = card["deck"]
            if deck_name not in decks:
                deck_id = deterministic_deck_id(deck_name)
                decks[deck_name] = genanki.Deck(deck_id, deck_name)
                deck_card_counts[deck_name] = 0

            # Deterministic GUID based on deck name and question
            guid = genanki.guid_for(deck_name, card["question"])

            note = genanki.Note(
                model=model,
                fields=[
                    card["question"].strip(),
                    card["answer"].strip(),
                    card["topic"].strip(),
                    card["deck"].strip(),
                ],
                tags=card.get("tags", []),
                guid=guid,
            )

            decks[deck_name].add_note(note)
            deck_card_counts[deck_name] += 1
            all_cards_flat.append(card)

    total_cards = len(all_cards_flat)
    print(f"\nTotal curated cards: {total_cards}")
    print(f"Total subdecks created: {len(decks)}")

    # 1. Export .apkg package
    apkg_path = OUTPUT_DIR / "web_tech_notes.apkg"
    print(f"\nWriting Anki package (.apkg) to: {apkg_path.resolve()}")
    package = genanki.Package(list(decks.values()))
    package.write_to_file(str(apkg_path))
    print(f"  [OK] Successfully generated: {apkg_path.name} ({os.path.getsize(apkg_path):,} bytes)")

    # 2. Export Partitioned .tsv files
    print("\nExporting TSV files for manual inspection & versatile import...")

    tsv_header = "#separator:tab\n#html:true\n#tags column:5\n#columns:Question\tAnswer\tTopic\tDeck\tTags\n"

    for domain, cards in ALL_CARDS.items():
        domain_tsv_path = OUTPUT_DIR / f"{domain}.tsv"
        with open(domain_tsv_path, "w", encoding="utf-8") as f:
            f.write(tsv_header)
            for c in cards:
                q = clean_html_for_tsv(c["question"])
                a = clean_html_for_tsv(c["answer"])
                topic = clean_html_for_tsv(c["topic"])
                deck = clean_html_for_tsv(c["deck"])
                tags = " ".join(c.get("tags", []))
                f.write(f"{q}\t{a}\t{topic}\t{deck}\t{tags}\n")
        print(f"  [OK] {domain_tsv_path.name} ({len(cards)} cards)")

    # 3. Export Master .tsv file
    master_tsv_path = OUTPUT_DIR / "web_tech_all.tsv"
    with open(master_tsv_path, "w", encoding="utf-8") as f:
        f.write(tsv_header)
        for c in all_cards_flat:
            q = clean_html_for_tsv(c["question"])
            a = clean_html_for_tsv(c["answer"])
            topic = clean_html_for_tsv(c["topic"])
            deck = clean_html_for_tsv(c["deck"])
            tags = " ".join(c.get("tags", []))
            f.write(f"{q}\t{a}\t{topic}\t{deck}\t{tags}\n")
    print(f"  [OK] {master_tsv_path.name} ({total_cards} cards)")

    # 4. Write README.md with Import Instructions
    readme_path = OUTPUT_DIR / "README.md"
    write_readme(readme_path, total_cards, domain_card_counts, deck_card_counts)
    print(f"  [OK] {readme_path.name} written with full documentation.")

    print("\n" + "=" * 60)
    print("  Generation Complete! Summary:")
    print("=" * 60)
    for domain, count in domain_card_counts.items():
        print(f"  - {domain.title():15}: {count:3} cards")
    print(f"  - {'TOTAL':15}: {total_cards:3} cards")
    print("=" * 60)

def write_readme(path: Path, total_cards: int, domain_counts: dict, deck_counts: dict):
    lines = [
        "# Web Technology Anki Flashcards",
        "",
        "In-depth, production-oriented Anki flashcards extracted directly from the Web Tech documentation in `docs/`.",
        "",
        "## Summary Statistics",
        f"- **Total Flashcards:** {total_cards}",
        f"- **JavaScript:** {domain_counts.get('javascript', 0)} cards",
        f"- **TypeScript:** {domain_counts.get('typescript', 0)} cards",
        f"- **React:** {domain_counts.get('react', 0)} cards",
        f"- **Backend Engineering:** {domain_counts.get('backend', 0)} cards",
        "",
        "## Included Files",
        "",
        "| File | Description |",
        "| :--- | :--- |",
        "| [`web_tech_notes.apkg`](./web_tech_notes.apkg) | **Primary One-Click Package**. Imports all subdecks, styling, and dark mode templates directly into Anki. |",
        "| [`web_tech_all.tsv`](./web_tech_all.tsv) | Complete TSV file containing all cards for editing or importing into Quizlet/RemNote. |",
        "| [`javascript.tsv`](./javascript.tsv) | JavaScript-only deck in TSV format. |",
        "| [`typescript.tsv`](./typescript.tsv) | TypeScript-only deck in TSV format. |",
        "| [`react.tsv`](./react.tsv) | React-only deck in TSV format. |",
        "| [`backend.tsv`](./backend.tsv) | Backend Engineering deck in TSV format. |",
        "",
        "## How to Import into Anki",
        "",
        "### Option 1: One-Click `.apkg` Import (Recommended)",
        "1. Download or locate `anki/web_tech_notes.apkg`.",
        "2. Double-click the `.apkg` file on your computer (or open Anki and choose **File &rarr; Import...**).",
        "3. Anki will automatically create the `Web Tech` deck and all nested subdecks with custom CSS styling and dark mode support.",
        "",
        "### Option 2: TSV Text Import",
        "1. Open Anki.",
        "2. Click **File &rarr; Import...** and select any `.tsv` file.",
        "3. Ensure the delimiter is set to **Tab** and **Allow HTML in fields** is enabled.",
        "4. Map Field 1 to `Front/Question`, Field 2 to `Back/Answer`, Field 3 to `Topic`, Field 4 to `Deck`, and Field 5 to `Tags`.",
        "",
        "## Hierarchical Subdeck Structure",
        "",
    ]

    for deck_name, count in sorted(deck_counts.items()):
        lines.append(f"- **`{deck_name}`**: {count} cards")

    lines.extend([
        "",
        "## How to Regenerate",
        "To update or add new cards, run:",
        "```bash",
        "python scripts/generate_anki_cards.py",
        "```",
    ])

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
