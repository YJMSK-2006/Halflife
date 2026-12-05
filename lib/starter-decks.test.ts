import { describe, expect, it } from "vitest";

import german from "@/content/decks/german-a1.json";
import techDev from "@/content/decks/tech-dev-essentials.json";
import { cardLangForSourceKey, starterLang } from "@/lib/starter-lang";

import {
  getStarterDeck,
  missingStarterDecks,
  sourceKeyPrefix,
  STARTER_DECKS,
  starterCardRows,
} from "./starter-decks";

describe("starter-deck registry", () => {
  it("registers German A1 and Tech & Dev Essentials with unique keys", () => {
    expect(STARTER_DECKS.map((d) => d.key)).toEqual(["german-a1", "tech-dev-essentials"]);
    expect(new Set(STARTER_DECKS.map((d) => d.key)).size).toBe(STARTER_DECKS.length);
  });

  it("takes names, descriptions and counts from the JSON, not a copy", () => {
    const g = getStarterDeck("german-a1")!;
    const t = getStarterDeck("tech-dev-essentials")!;
    expect([g.name, g.description, g.cardCount]).toEqual([german.name, german.description, 300]);
    expect([t.name, t.description, t.cardCount]).toEqual([techDev.name, techDev.description, 200]);
    expect(g.cards).toBe(german.cards);
    expect(t.cards).toBe(techDev.cards);
  });

  it("gives every card a unique key under its deck's prefix, and a front and back", () => {
    for (const deck of STARTER_DECKS) {
      const keys = deck.cards.map((c) => c.key);
      expect(new Set(keys).size).toBe(keys.length);
      expect(keys.every((k) => k.startsWith(sourceKeyPrefix(deck)))).toBe(true);
      expect(deck.cards.every((c) => c.front && c.back)).toBe(true);
    }
  });

  it("returns null for unknown or malformed keys", () => {
    for (const bad of ["", "german", "German-A1", "german-a1:51", "tech", undefined, null, 7, {}, ["german-a1"]]) {
      expect(getStarterDeck(bad)).toBeNull();
    }
  });

  it("lists the decks the user has not copied, in registry order", () => {
    expect(missingStarterDecks([]).map((d) => d.key)).toEqual(["german-a1", "tech-dev-essentials"]);
    expect(missingStarterDecks(["german-a1"]).map((d) => d.key)).toEqual(["tech-dev-essentials"]);
    expect(missingStarterDecks(["tech-dev-essentials"]).map((d) => d.key)).toEqual(["german-a1"]);
    expect(missingStarterDecks(["german-a1", "tech-dev-essentials"])).toEqual([]);
  });

  it("builds card rows that keep order, fields and original keys", () => {
    for (const deck of STARTER_DECKS) {
      const rows = starterCardRows(deck, "deck-1");
      expect(rows).toHaveLength(deck.cardCount);
      rows.forEach((row, i) => {
        const c = deck.cards[i]!;
        expect(row).toEqual({
          deckId: "deck-1",
          front: c.front,
          back: c.back,
          example: c.example || null,
          note: c.note || null,
          sourceKey: c.key,
          position: i,
        });
      });
    }
  });

  it("marks only German cards as German", () => {
    expect(starterLang("german-a1")).toBe("de");
    expect(cardLangForSourceKey(german.cards[0]!.key)).toBe("de");
    expect(cardLangForSourceKey(techDev.cards[0]!.key)).toBeUndefined();
    expect(cardLangForSourceKey(null)).toBeUndefined();
    expect(cardLangForSourceKey("nonsense")).toBeUndefined();
  });
});
