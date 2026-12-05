import { describe, expect, it } from "vitest";

import german from "@/content/decks/german-a1.json";
import techDev from "@/content/decks/tech-dev-essentials.json";

import { copyStarterDeckForUser, type StarterStore } from "./starter-copy";
import { sourceKeyPrefix, STARTER_DECKS } from "./starter-decks";

interface Deck {
  id: string;
  userId: string;
  name: string;
  description: string | null;
  starterKey: string | null;
}
interface Card {
  deckId: string;
  sourceKey: string | null;
  position: number;
  front: string;
  back: string;
  example: string | null;
  note: string | null;
}

/**
 * An in-memory stand-in for the database. Transactions run one at a time, which is
 * what the advisory lock guarantees for one user and starter deck; `locks` records
 * that the copy asked for it. This tests the rules, not Postgres.
 */
function fakeStore() {
  const decks: Deck[] = [];
  const cards: Card[] = [];
  const locks: string[] = [];
  let chain: Promise<unknown> = Promise.resolve();
  let nextId = 1;
  const store: StarterStore = {
    transaction: (fn) => {
      const run = chain.then(() => {
        const snapshot = { decks: decks.length, cards: cards.length };

        const tx = {
          lock: async (u: string, k: string) => {
            locks.push(`${u}|${k}`);
          },

          lockAccountLimits: async () => {},

          countDecks: async (u: string) =>
            decks.filter((d) => d.userId === u).length,

          countCards: async (u: string) => {
            const owned = new Set(
              decks.filter((d) => d.userId === u).map((d) => d.id),
            );
            return cards.filter((c) => owned.has(c.deckId)).length;
          },

          findDeckId: async (u: string, k: string) => {
            return (
              decks.find(
                (d) => d.userId === u && d.starterKey === k,
              )?.id ?? null
            );
          },

          insertDeck: async (
            userId: string,
            deck: { key: string; name: string; description: string },
          ) => {
            const id = `deck-${nextId++}`;

            decks.push({
              id,
              userId,
              name: deck.name,
              description: deck.description,
              starterKey: deck.key,
            });

            return id;
          },

          insertCards: async (rows: Card[]) => {
            cards.push(...rows);
          },
        };

        return fn(tx).catch((e) => {
          decks.length = snapshot.decks;
          cards.length = snapshot.cards;
          throw e;
        });
      });
      chain = run.catch(() => undefined);
      return run;
    },
  };
  return { store, decks, cards, locks };
}

const cardsOf = (cards: Card[], deckId: string) => cards.filter((c) => c.deckId === deckId);


function fillAccount(
  decks: Deck[],
  cards: Card[],
  userId: string,
  deckCount: number,
  cardCount: number,
) {
  for (let i = 0; i < deckCount; i++) {
    const id = `filler-deck-${i}`;
    decks.push({
      id,
      userId,
      name: `Filler ${i}`,
      description: null,
      starterKey: null,
    });
  }

  if (cardCount > 0) {
    const deckId =
      decks.find((d) => d.userId === userId)?.id ??
      `filler-card-deck-${userId}`;

    if (!decks.some((d) => d.id === deckId)) {
      decks.push({
        id: deckId,
        userId,
        name: "Filler cards",
        description: null,
        starterKey: null,
      });
    }

    for (let i = 0; i < cardCount; i++) {
      cards.push({
        deckId,
        sourceKey: null,
        position: i,
        front: `Filler front ${i}`,
        back: `Filler back ${i}`,
        example: null,
        note: null,
      });
    }
  }
}

describe("copyStarterDeckForUser", () => {
  it.each(STARTER_DECKS)("copies $key with every card, in order, keeping keys", async (deck) => {
    const { store, decks, cards } = fakeStore();
    const result = await copyStarterDeckForUser(store, "u1", deck.key);
    expect(result.status).toBe("created");
    if (result.status !== "created") {
      throw new Error(`Expected created, received ${result.status}`);
    }
    expect(decks).toEqual([
      {
        id: result.deckId,
        userId: "u1",
        name: deck.name,
        description: deck.description,
        starterKey: deck.key,
      },
    ]);
    const copied = cardsOf(cards, result.deckId);
    expect(copied).toHaveLength(deck.cardCount);
    expect(copied.map((c) => c.position)).toEqual(deck.cards.map((_, i) => i));
    expect(copied.map((c) => c.sourceKey)).toEqual(deck.cards.map((c) => c.key));
    copied.forEach((row, i) => {
      const c = deck.cards[i]!;
      expect([row.front, row.back, row.example, row.note]).toEqual([c.front, c.back, c.example || null, c.note || null]);
    });
  });

  it("creates 300 German and 200 Tech & Dev cards", async () => {
    const { store, decks, cards } = fakeStore();
    const g = await copyStarterDeckForUser(store, "u1", "german-a1");
    const t = await copyStarterDeckForUser(store, "u1", "tech-dev-essentials");
    expect(decks).toHaveLength(2);
    if (g.status !== "created" || t.status !== "created") {
      throw new Error("Expected both starter decks to be created");
    }
    expect(cardsOf(cards, g.deckId)).toHaveLength(300);
    expect(cardsOf(cards, t.deckId)).toHaveLength(200);
    expect(german.cards).toHaveLength(300);
    expect(techDev.cards).toHaveLength(200);
  });

  it("ignores an unknown or malformed key and writes nothing", async () => {
    const { store, decks, cards, locks } = fakeStore();
    for (const bad of ["", "french-a1", "german-a1:51", undefined, null, 3]) {
      expect(await copyStarterDeckForUser(store, "u1", bad)).toEqual({ status: "unknown" });
    }
    expect([decks.length, cards.length, locks.length]).toEqual([0, 0, 0]);
  });

  it("returns the existing deck instead of copying a deck twice", async () => {
    const { store, decks, cards } = fakeStore();
    const first = await copyStarterDeckForUser(store, "u1", "german-a1");
    const again = await copyStarterDeckForUser(store, "u1", "german-a1");
    expect(first.status).toBe("created");
    expect(again).toEqual({ status: "existing", deckId: (first as { deckId: string }).deckId });
    expect(decks).toHaveLength(1);
    expect(cards).toHaveLength(300);
  });

  it("keeps duplicate protection independent per starter deck", async () => {
    // German first, then Tech & Dev, and the other way round.
    for (const order of [
      ["german-a1", "tech-dev-essentials"],
      ["tech-dev-essentials", "german-a1"],
    ]) {
      const { store, decks } = fakeStore();
      const results = [];
      for (const key of order) results.push(await copyStarterDeckForUser(store, "u1", key));
      expect(results.map((r) => r.status)).toEqual(["created", "created"]);
      expect(decks).toHaveLength(2);
      // Each is now protected on its own.
      for (const key of order) expect((await copyStarterDeckForUser(store, "u1", key)).status).toBe("existing");
      expect(decks).toHaveLength(2);
    }
  });

  it("makes one deck when the same form is submitted many times at once", async () => {
    const { store, decks, cards, locks } = fakeStore();
    const results = await Promise.all(
      Array.from({ length: 8 }, () => copyStarterDeckForUser(store, "u1", "tech-dev-essentials")),
    );
    expect(results.filter((r) => r.status === "created")).toHaveLength(1);
    expect(new Set(results.map((r) => (r as { deckId: string }).deckId)).size).toBe(1);
    expect(decks).toHaveLength(1);
    expect(cards).toHaveLength(200);
    expect(new Set(locks)).toEqual(new Set(["u1|tech-dev-essentials"]));
  });

  it("copies the same deck for different users", async () => {
    const { store, decks } = fakeStore();
    await copyStarterDeckForUser(store, "u1", "german-a1");
    const other = await copyStarterDeckForUser(store, "u2", "german-a1");
    expect(other.status).toBe("created");
    expect(decks.map((d) => d.userId)).toEqual(["u1", "u2"]);
  });

  it("rolls back the deck when the card insert fails", async () => {
    const { store, decks, cards } = fakeStore();
    const failing: StarterStore = {
      transaction: (fn) => store.transaction((tx) => fn({ ...tx, insertCards: async () => Promise.reject(new Error("boom")) })),
    };
    await expect(copyStarterDeckForUser(failing, "u1", "german-a1")).rejects.toThrow("boom");
    expect([decks.length, cards.length]).toEqual([0, 0]);
    expect((await copyStarterDeckForUser(store, "u1", "german-a1")).status).toBe("created");
  });

  it("matches a deck by key prefix, so one key never matches another", () => {
    const prefixes = STARTER_DECKS.map((d) => sourceKeyPrefix(d));
    for (const a of prefixes) for (const b of prefixes) if (a !== b) expect(a.startsWith(b)).toBe(false);
  });


  it("allows copying when the account has 49 decks", async () => {
    const { store, decks } = fakeStore();

    fillAccount(decks, [], "u1", 49, 0);

    const result = await copyStarterDeckForUser(
      store,
      "u1",
      "tech-dev-essentials",
    );

    expect(result.status).toBe("created");
    expect(decks.filter((d) => d.userId === "u1")).toHaveLength(50);
  });

  it("refuses copying when the account already has 50 decks without writing", async () => {
    const { store, decks, cards } = fakeStore();

    fillAccount(decks, cards, "u1", 50, 0);

    const before = [decks.length, cards.length];

    const result = await copyStarterDeckForUser(
      store,
      "u1",
      "tech-dev-essentials",
    );

    expect(result).toEqual({ status: "deck-limit" });
    expect([decks.length, cards.length]).toEqual(before);
  });

  it("allows copying exactly up to 20,000 cards", async () => {
    const { store, decks, cards } = fakeStore();

    fillAccount(decks, cards, "u1", 1, 19_800);

    const result = await copyStarterDeckForUser(
      store,
      "u1",
      "tech-dev-essentials",
    );

    expect(result.status).toBe("created");
    expect(cards.filter((c) =>
      decks.some((d) => d.userId === "u1" && d.id === c.deckId),
    )).toHaveLength(20_000);
  });

  it("refuses copying when the card limit would be exceeded", async () => {
    const { store, decks, cards } = fakeStore();

    fillAccount(decks, cards, "u1", 1, 19_801);

    const before = [decks.length, cards.length];

    const result = await copyStarterDeckForUser(
      store,
      "u1",
      "tech-dev-essentials",
    );

    expect(result).toEqual({
      status: "card-limit",
      have: 19_801,
      adding: 200,
    });

    expect([decks.length, cards.length]).toEqual(before);
  });

  it("returns an existing copy even when both account limits are reached", async () => {
    const { store, decks, cards } = fakeStore();

    const first = await copyStarterDeckForUser(
      store,
      "u1",
      "german-a1",
    );

    if (first.status !== "created") {
      throw new Error("Expected German A1 to be created");
    }

    // 49 additional decks makes 50 total.
    // 19,700 additional cards makes 20,000 total.
    fillAccount(decks, cards, "u1", 49, 19_700);

    const before = [decks.length, cards.length];

    const result = await copyStarterDeckForUser(
      store,
      "u1",
      "german-a1",
    );

    expect(result).toEqual({
      status: "existing",
      deckId: first.deckId,
    });

    expect([decks.length, cards.length]).toEqual(before);
  });
  it("recognises an existing starter deck even after all its cards are deleted", async () => {
    const { store, decks, cards } = fakeStore();

    const first = await copyStarterDeckForUser(store, "u1", "german-a1");

    if (first.status !== "created") {
      throw new Error("Expected German A1 to be created");
    }

    cards.splice(0, cards.length);

    const again = await copyStarterDeckForUser(store, "u1", "german-a1");

    expect(again).toEqual({
      status: "existing",
      deckId: first.deckId,
    });

    expect(decks).toHaveLength(1);
    expect(cards).toHaveLength(0);
  });

});
