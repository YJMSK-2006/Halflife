/**
 * The language of each starter deck's card text, by deck key. Kept apart from the
 * registry so client components can mark a card's language without pulling the
 * card datasets into the browser bundle. A deck not listed here inherits the page's language.
 */
const STARTER_LANGS: Record<string, string> = {
  "german-a1": "de",
};

export function starterLang(deckKey: string): string | null {
  return STARTER_LANGS[deckKey] ?? null;
}

/** The language of a card copied from a starter deck, from its sourceKey (`<deckKey>:<n>`), else undefined. */
export function cardLangForSourceKey(sourceKey: string | null | undefined): string | undefined {
  if (!sourceKey) return undefined;
  const sep = sourceKey.indexOf(":");
  return sep < 0 ? undefined : (starterLang(sourceKey.slice(0, sep)) ?? undefined);
}
