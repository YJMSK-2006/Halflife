
import { getStarterDeck, starterCardRows, type StarterDeck } from "@/lib/starter-decks";
import { MAX_CARDS, MAX_DECKS } from "@/lib/limits";

export interface StarterTx {
  lock(userId: string, starterKey: string): Promise<void>;
  lockAccountLimits(userId: string): Promise<void>;
  findDeckId(userId: string, starterKey: string): Promise<string | null>;
  countDecks(userId: string): Promise<number>;
  countCards(userId: string): Promise<number>;
  insertDeck(userId: string, deck: StarterDeck): Promise<string>;
  insertCards(rows: ReturnType<typeof starterCardRows>): Promise<void>;
}

export interface StarterStore {
  transaction<T>(fn: (tx: StarterTx) => Promise<T>): Promise<T>;
}

export type CopyStarterResult =
  | { status: "unknown" }
  | { status: "created" | "existing"; deckId: string }
  | { status: "deck-limit" }
  | { status: "card-limit"; have: number; adding: number };

export async function copyStarterDeckForUser(
  store: StarterStore,
  userId: string,
  starterKey: unknown,
): Promise<CopyStarterResult> {
  const deck = getStarterDeck(starterKey);
  if (!deck) return { status: "unknown" };

  return store.transaction(async (tx) => {
    // Consistent lock order: starter-specific lock, then account lock.
    await tx.lock(userId, deck.key);
    await tx.lockAccountLimits(userId);

    // An existing copy takes priority over account limits.
    const existing = await tx.findDeckId(userId, deck.key);
    if (existing) return { status: "existing", deckId: existing };

    if ((await tx.countDecks(userId)) >= MAX_DECKS) {
      return { status: "deck-limit" };
    }

    const have = await tx.countCards(userId);
    if (have + deck.cardCount > MAX_CARDS) {
      return {
        status: "card-limit",
        have,
        adding: deck.cardCount,
      };
    }

    const deckId = await tx.insertDeck(userId, deck);
    await tx.insertCards(starterCardRows(deck, deckId));

    return { status: "created", deckId };
  });
}
