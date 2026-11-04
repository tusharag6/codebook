# Web Technology Anki Flashcards

In-depth, production-oriented Anki flashcards extracted directly from the Web Tech documentation in `docs/`.

## Summary Statistics
- **Total Flashcards:** 142
- **JavaScript:** 50 cards
- **TypeScript:** 36 cards
- **React:** 24 cards
- **Backend Engineering:** 32 cards

## Included Files

| File | Description |
| :--- | :--- |
| [`web_tech_notes.apkg`](./web_tech_notes.apkg) | **Primary One-Click Package**. Imports all subdecks, styling, and dark mode templates directly into Anki. |
| [`web_tech_all.tsv`](./web_tech_all.tsv) | Complete TSV file containing all cards for editing or importing into Quizlet/RemNote. |
| [`javascript.tsv`](./javascript.tsv) | JavaScript-only deck in TSV format. |
| [`typescript.tsv`](./typescript.tsv) | TypeScript-only deck in TSV format. |
| [`react.tsv`](./react.tsv) | React-only deck in TSV format. |
| [`backend.tsv`](./backend.tsv) | Backend Engineering deck in TSV format. |

## How to Import into Anki

### Option 1: One-Click `.apkg` Import (Recommended)
1. Download or locate `anki/web_tech_notes.apkg`.
2. Double-click the `.apkg` file on your computer (or open Anki and choose **File &rarr; Import...**).
3. Anki will automatically create the `Web Tech` deck and all nested subdecks with custom CSS styling and dark mode support.

### Option 2: TSV Text Import
1. Open Anki.
2. Click **File &rarr; Import...** and select any `.tsv` file.
3. Ensure the delimiter is set to **Tab** and **Allow HTML in fields** is enabled.
4. Map Field 1 to `Front/Question`, Field 2 to `Back/Answer`, Field 3 to `Topic`, Field 4 to `Deck`, and Field 5 to `Tags`.

## Hierarchical Subdeck Structure

- **`Web Tech::Backend::API Architecture & Errors`**: 3 cards
- **`Web Tech::Backend::Aggregation & Pagination`**: 2 cards
- **`Web Tech::Backend::Architecture & Setup`**: 4 cards
- **`Web Tech::Backend::Auth & Security`**: 5 cards
- **`Web Tech::Backend::Controllers & CRUD`**: 2 cards
- **`Web Tech::Backend::Database & Mongoose`**: 8 cards
- **`Web Tech::Backend::Express & Middlewares`**: 2 cards
- **`Web Tech::Backend::File Uploads`**: 2 cards
- **`Web Tech::Backend::HTTP & Headers`**: 4 cards
- **`Web Tech::JavaScript::Arrays & Objects`**: 9 cards
- **`Web Tech::JavaScript::Async & Event Loop`**: 8 cards
- **`Web Tech::JavaScript::Coercion & Equality`**: 5 cards
- **`Web Tech::JavaScript::DOM & Events`**: 8 cards
- **`Web Tech::JavaScript::Data Types & Memory`**: 6 cards
- **`Web Tech::JavaScript::Functions & Closures`**: 5 cards
- **`Web Tech::JavaScript::OOP & Prototypes`**: 5 cards
- **`Web Tech::JavaScript::Scoping & Variables`**: 4 cards
- **`Web Tech::React::Context API`**: 1 cards
- **`Web Tech::React::Core & Virtual DOM`**: 6 cards
- **`Web Tech::React::Forms & Lifecycle`**: 2 cards
- **`Web Tech::React::Hooks`**: 8 cards
- **`Web Tech::React::Optimization`**: 2 cards
- **`Web Tech::React::React Router`**: 3 cards
- **`Web Tech::React::State & Immutability`**: 2 cards
- **`Web Tech::TypeScript::Advanced Types`**: 5 cards
- **`Web Tech::TypeScript::Arrays, Tuples & Enums`**: 3 cards
- **`Web Tech::TypeScript::Compiler & Architecture`**: 5 cards
- **`Web Tech::TypeScript::Declarations & .d.ts`**: 1 cards
- **`Web Tech::TypeScript::Functions`**: 2 cards
- **`Web Tech::TypeScript::Generics`**: 3 cards
- **`Web Tech::TypeScript::Interfaces & Types`**: 2 cards
- **`Web Tech::TypeScript::Narrowing & Guards`**: 2 cards
- **`Web Tech::TypeScript::Objects & Types`**: 3 cards
- **`Web Tech::TypeScript::Operators & Assertions`**: 2 cards
- **`Web Tech::TypeScript::React Typing`**: 5 cards
- **`Web Tech::TypeScript::Types & Primitives`**: 3 cards

## How to Regenerate
To update or add new cards, run:
```bash
python scripts/generate_anki_cards.py
```
