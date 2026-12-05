import { and, asc, count, eq, isNull, lte, sql } from "drizzle-orm";
import { accountLimitLock } from "@/lib/limits";
import { db, schema } from "@/lib/db";
import type { StarterStore } from "@/lib/starter-copy";
import { STARTER_DECKS } from "@/lib/starter-decks";
export interface DeckSummary {
  id: string;
  name: string;
  description: string | null;
  createdAt: Date;
  cards: number;
  due: number;
  fresh: number;
}

type Reader = Pick<typeof db, "select">;

/** Find a user's starter deck by its permanent starter key. */
export function findStarterDeckId(
  reader: Reader,
  userId: string,
  starter: { key: string },
) {
  return reader
    .select({ id: schema.decks.id })
    .from(schema.decks)
    .where(
      and(
        eq(schema.decks.userId, userId),
        eq(schema.decks.starterKey, starter.key),
      ),
    )
    .limit(1);
}

/** Whether the user already holds a copy of this starter deck. */
export async function hasStarterDeck(userId: string, starterKey: string): Promise<boolean> {
  const starter = STARTER_DECKS.find((d) => d.key === starterKey);
  if (!starter) return false;
  const [row] = await findStarterDeckId(db, userId, starter);
  return !!row;
}

/** The keys of the starter decks the user already holds, in one query. */
export async function ownedStarterDeckKeys(userId: string): Promise<string[]> {
  const rows = await db
    .selectDistinct({ starterKey: schema.decks.starterKey })
    .from(schema.decks)
    .where(
      and(
        eq(schema.decks.userId, userId),
        sql`${schema.decks.starterKey} is not null`,
      ),
    );

  const ownedKeys = new Set(
    rows.map((row) => row.starterKey).filter((key): key is string => key !== null),
  );

  return STARTER_DECKS.filter((deck) => ownedKeys.has(deck.key)).map(
    (deck) => deck.key,
  );
}


/** The database side of copying a starter deck. */
export const starterStore: StarterStore = {
  transaction: (fn) =>
    db.transaction((tx) =>
      fn({
        // Per-starter transaction-scoped advisory lock.
        lock: async (userId, starterKey) => {
          await tx.execute(
            sql`select pg_advisory_xact_lock(
              hashtext(${userId}),
              hashtext(${starterKey})
            )`,
          );
        },

        // Shared account-limit lock.
        lockAccountLimits: async (userId) => {
          await tx.execute(accountLimitLock(userId));
        },

        // Find an existing starter deck using its permanent starter key.
        findDeckId: async (userId, starterKey) => {
          const [row] = await findStarterDeckId(tx, userId, {
            key: starterKey,
          });

          return row?.id ?? null;
        },

        // Count all decks belonging to this user.
        countDecks: async (userId) => {
          const [row] = await tx
            .select({ n: count() })
            .from(schema.decks)
            .where(eq(schema.decks.userId, userId));

          return row?.n ?? 0;
        },

        // Count all cards across this user's decks.
        countCards: async (userId) => {
          const [row] = await tx
            .select({ n: count() })
            .from(schema.cards)
            .innerJoin(
              schema.decks,
              eq(schema.decks.id, schema.cards.deckId),
            )
            .where(eq(schema.decks.userId, userId));

          return row?.n ?? 0;
        },

        // Insert the starter deck with its permanent identity.
        insertDeck: async (userId, deck) => {
          const [row] = await tx
            .insert(schema.decks)
            .values({
              userId,
              name: deck.name,
              description: deck.description,
              starterKey: deck.key,
            })
            .returning({ id: schema.decks.id });

          return row!.id;
        },

        // Insert all starter cards.
        insertCards: async (rows) => {
          await tx.insert(schema.cards).values(rows);
        },
      }),
    ),
};


/** Every deck of the user with card, due and never-seen counts. */
export async function listDecks(userId: string, now = new Date()): Promise<DeckSummary[]> {
  const rows = await db
    .select({
      id: schema.decks.id,
      name: schema.decks.name,
      description: schema.decks.description,
      createdAt: schema.decks.createdAt,
      cards: count(schema.cards.id),
      due: count(sql`case when ${schema.cardState.dueAt} <= ${now} then 1 end`),
      fresh: count(sql`case when ${schema.cards.id} is not null and ${schema.cardState.cardId} is null then 1 end`),
    })
    .from(schema.decks)
    .leftJoin(schema.cards, eq(schema.cards.deckId, schema.decks.id))
    .leftJoin(
      schema.cardState,
      and(eq(schema.cardState.cardId, schema.cards.id), eq(schema.cardState.userId, userId)),
    )
    .where(eq(schema.decks.userId, userId))
    .groupBy(schema.decks.id)
    .orderBy(asc(schema.decks.createdAt));
  return rows;
}

export async function getDeck(userId: string, deckId: string) {
  const [deck] = await db
    .select()
    .from(schema.decks)
    .where(and(eq(schema.decks.id, deckId), eq(schema.decks.userId, userId)))
    .limit(1);
  return deck ?? null;
}

export interface CardRow {
  id: string;
  front: string;
  back: string;
  example: string | null;
  note: string | null;
  createdAt: Date;
  state: {
    seen: number;
    correct: number;
    wrong: number;
    firstSeenAt: Date | null;
    lastReviewedAt: Date | null;
    lastResponseMs: number | null;
    dueAt: Date | null;
    halfLifeDays: number | null;
    scheduler: "classic" | "halflife" | null;
  } | null;
}

export async function listCards(userId: string, deckId: string): Promise<CardRow[]> {
  const rows = await db
    .select({
      id: schema.cards.id,
      front: schema.cards.front,
      back: schema.cards.back,
      example: schema.cards.example,
      note: schema.cards.note,
      createdAt: schema.cards.createdAt,
      seen: schema.cardState.seen,
      correct: schema.cardState.correct,
      wrong: schema.cardState.wrong,
      firstSeenAt: schema.cardState.firstSeenAt,
      lastReviewedAt: schema.cardState.lastReviewedAt,
      lastResponseMs: schema.cardState.lastResponseMs,
      dueAt: schema.cardState.dueAt,
      halfLifeDays: schema.cardState.halfLifeDays,
      scheduler: schema.cardState.scheduler,
    })
    .from(schema.cards)
    .leftJoin(
      schema.cardState,
      and(eq(schema.cardState.cardId, schema.cards.id), eq(schema.cardState.userId, userId)),
    )
    .where(eq(schema.cards.deckId, deckId))
    .orderBy(asc(schema.cards.position), asc(schema.cards.createdAt));
  return rows.map(({ seen, correct, wrong, firstSeenAt, lastReviewedAt, lastResponseMs, dueAt, halfLifeDays, scheduler, ...card }) => ({
    ...card,
    state:
      seen === null
        ? null
        : { seen, correct: correct!, wrong: wrong!, firstSeenAt, lastReviewedAt, lastResponseMs, dueAt, halfLifeDays, scheduler },
  }));
}

export async function countDue(userId: string, deckId: string, now = new Date()): Promise<number> {
  const [row] = await db
    .select({ n: count() })
    .from(schema.cardState)
    .innerJoin(schema.cards, eq(schema.cards.id, schema.cardState.cardId))
    .where(and(eq(schema.cardState.userId, userId), eq(schema.cards.deckId, deckId), lte(schema.cardState.dueAt, now)));
  return row?.n ?? 0;
}

export async function countDueBefore(userId: string, deckId: string, before: Date): Promise<number> {
  return countDue(userId, deckId, before);
}

export async function countNeverSeen(userId: string, deckId: string): Promise<number> {
  const [row] = await db
    .select({ n: count() })
    .from(schema.cards)
    .leftJoin(
      schema.cardState,
      and(eq(schema.cardState.cardId, schema.cards.id), eq(schema.cardState.userId, userId)),
    )
    .where(and(eq(schema.cards.deckId, deckId), isNull(schema.cardState.cardId)));
  return row?.n ?? 0;
}
