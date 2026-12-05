
import { PgDialect } from "drizzle-orm/pg-core";
import { describe, expect, it } from "vitest";

import { db } from "@/lib/db";
import { findStarterDeckId } from "./decks";
import { STARTER_DECKS } from "./starter-decks";

// These build queries and read their SQL; nothing connects to a database.
describe("starter-deck availability query", () => {
  const dialect = new PgDialect();

  it.each(STARTER_DECKS)("scopes the check to the user and to $key", (deck) => {
    const q = dialect.sqlToQuery(
      findStarterDeckId(db, "user-1", deck).getSQL(),
    );

    expect(q.sql).toContain('"decks"."user_id" = $1');
    expect(q.sql).toContain('"decks"."starter_key" = $2');
    expect(q.params.slice(0, 2)).toEqual(["user-1", deck.key]);
  });

  it("uses a different key for each starter deck", () => {
    const keys = STARTER_DECKS.map(
      (deck) =>
        dialect.sqlToQuery(
          findStarterDeckId(db, "u", deck).getSQL(),
        ).params[1],
    );

    expect(new Set(keys).size).toBe(STARTER_DECKS.length);
  });

  it("does not depend on cards or source_key", () => {
    const q = dialect.sqlToQuery(
      findStarterDeckId(db, "user-1", STARTER_DECKS[0]!).getSQL(),
    );

    expect(q.sql).not.toContain('"cards"');
    expect(q.sql).not.toContain("source_key");
  });
});
