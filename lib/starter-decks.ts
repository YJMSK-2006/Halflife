/**
 * The starter-deck registry. Pure data and helpers: no database, no server-only
 * imports, so server actions, pages and client components can all use it.
 *
 * Adding a starter deck means adding a JSON file under content/decks and one
 * entry in STARTER_DECKS. Names, descriptions and cards come from the JSON.
 */

import german from "@/content/decks/german-a1.json";
import techDev from "@/content/decks/tech-dev-essentials.json";
import { starterLang } from "@/lib/starter-lang";

export interface StarterCard {
  key: string;
  front: string;
  back: string;
  example: string | null;
  note: string | null;
}

/** The shape of a content/decks/*.json file. */
export interface StarterDataset {
  key: string;
  name: string;
  description: string;
  license: string;
  cards: StarterCard[];
}

export interface StarterDeck {
  /** Unique key. Also the prefix of every card's sourceKey (`<key>:<n>`). */
  key: string;
  name: string;
  description: string;
  license: string;
  cardCount: number;
  /** BCP 47 language of the card text, or null when the page's own language applies. */
  lang: string | null;
  cards: readonly StarterCard[];
}

function define(dataset: StarterDataset): StarterDeck {
  return {
    key: dataset.key,
    name: dataset.name,
    description: dataset.description,
    license: dataset.license,
    cardCount: dataset.cards.length,
    lang: starterLang(dataset.key),
    cards: dataset.cards,
  };
}

/** Display order: German A1 first, as before. */
export const STARTER_DECKS: readonly StarterDeck[] = [
  define(german as StarterDataset),
  define(techDev as StarterDataset),
];

export const STARTER_DECK_KEYS: readonly string[] = STARTER_DECKS.map((d) => d.key);

/** The starter deck registered under this key, or null for an unknown or malformed key. */
export function getStarterDeck(key: unknown): StarterDeck | null {
  if (typeof key !== "string") return null;
  return STARTER_DECKS.find((d) => d.key === key) ?? null;
}

/**
 * The prefix every sourceKey of a starter deck starts with. The trailing colon
 * keeps one key from matching another that merely starts with the same letters.
 */
export function sourceKeyPrefix(deck: Pick<StarterDeck, "key">): string {
  return `${deck.key}:`;
}

/** The starter deck a card's sourceKey belongs to, or null for a card that is not from a starter deck. */
export function starterDeckForSourceKey(sourceKey: string | null | undefined): StarterDeck | null {
  if (!sourceKey) return null;
  return STARTER_DECKS.find((d) => sourceKey.startsWith(sourceKeyPrefix(d))) ?? null;
}

/** The rows to insert for a starter deck's cards, in dataset order, keeping the original keys. */
export function starterCardRows(deck: StarterDeck, deckId: string) {
  return deck.cards.map((c, i) => ({
    deckId,
    front: c.front,
    back: c.back,
    // Empty strings become null, as for cards typed in by hand.
    example: c.example || null,
    note: c.note || null,
    sourceKey: c.key,
    position: i,
  }));
}

/** The starter decks whose keys are not in `ownedKeys`, in registry order. */
export function missingStarterDecks(ownedKeys: Iterable<string>): StarterDeck[] {
  const owned = new Set(ownedKeys);
  return STARTER_DECKS.filter((d) => !owned.has(d.key));
}
