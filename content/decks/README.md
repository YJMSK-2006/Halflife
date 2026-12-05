# Starter decks

## german-a1.csv

300 common German words for a beginner, one card each: `front,back,example,note`.
The front is the German word, nouns with their article. The back is the English.
The example is a short original German sentence. The note is the example in
English plus the plural or an irregular present form where that helps.

**How the words were chosen.** The German list from the
[FrequencyWords](https://github.com/hermitdave/FrequencyWords) project (2018,
built from OpenSubtitles) was walked in frequency order. Inflected forms were
folded into one lemma; articles, pronouns, prepositions, particles, names,
interjections and vulgarities were dropped; the first 328 content words were
kept and 28 removed by hand, mostly crime-drama vocabulary that subtitles
overweight. `build_german_a1.py` holds the list and rebuilds the CSV.

**Licence.** The FrequencyWords content is CC BY-SA 4.0, so this deck is
published under the same licence:
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Word selection derives from FrequencyWords by Hermit Dave. The English glosses
and the example sentences are original to this project.

Errors are likely at the margins. Corrections are welcome as pull requests.

## tech-dev-essentials.csv

200 essential programming and computer science concepts, one card each:
`front,back,example,note`. `tech-dev-essentials.json` carries the same cards in
the same structure as `german-a1.json` (`key`, `name`, `description`,
`license`, `cards`), with keys `tech-dev-essentials:001` to
`tech-dev-essentials:200`.

**Purpose.** Spaced-repetition retention of technical knowledge that comes up
in coursework, daily development and entry-level interviews: syntax people
forget, commonly confused pairs (list vs tuple, mutex vs semaphore, WHERE vs
HAVING) and core concepts. Difficulty is beginner to intermediate; language is
English.

**Audience.** Computer Science students, beginners learning to program,
aspiring and entry-level software engineers, DSA and coding interview
candidates, and AI/ML beginners.

**Card format.** The front is a short question or concept. The back is a
concise answer. The example is a short code or text snippet (Python, Java,
SQL, JavaScript, JSON, HTML, CSS, Git, HTTP or shell) and is empty on 36 cards
where a snippet adds nothing. The note starts with `Category: <name>`, because
the database has no category column, and may continue with ` | ` and a short
clarification.

**Categories (200 cards).**

| Category | Cards |
|---|---:|
| Programming Fundamentals | 20 |
| Python Programming | 20 |
| Java Programming | 15 |
| Data Structures & Algorithms | 25 |
| DBMS & SQL | 20 |
| Operating Systems | 15 |
| Computer Networks | 15 |
| Web Development & APIs | 20 |
| Git & GitHub | 10 |
| AI & Machine Learning | 20 |
| Software Engineering & OOP | 20 |

**Regenerate.** `python3 content/decks/build_tech_dev.py` rewrites the CSV and
JSON from the card list in the script (standard library only, deterministic,
UTF-8) and then prints a validation report: card count, category distribution,
key format and uniqueness, empty fields, duplicate fronts, CSV/JSON
consistency, and a syntax check of every example (Python with `ast`, SQL
against an in-memory SQLite database, JavaScript with `node --check` when Node
is installed, and structural checks for the other languages). It exits non-zero
if any check fails.

**Licence and attribution.** Every question, answer and example is original to
this project. No existing flashcard deck, textbook or dataset was copied or
used as a source, so this deck does not inherit the German deck's CC BY-SA
terms. It is published under the repository's [MIT licence](../../LICENSE).

Errors are possible. Corrections are welcome as pull requests.
