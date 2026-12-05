
import { sql } from "drizzle-orm";

export const MAX_DECKS = 50;
export const MAX_CARDS = 20_000;

/**
 * Shared transaction-level lock for account-limit-sensitive writes.
 *
 * Every operation that creates a deck or adds cards must acquire
 * this lock before checking account limits and writing data.
 */
export function accountLimitLock(userId: string) {
  return sql`
    SELECT pg_advisory_xact_lock(
      hashtext(${userId}),
      hashtext('halflife:account-limits')
    )
  `;
}
