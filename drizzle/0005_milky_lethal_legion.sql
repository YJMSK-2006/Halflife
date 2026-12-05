ALTER TABLE "decks" ADD COLUMN "starter_key" text;
--> statement-breakpoint

UPDATE "decks" d
SET "starter_key" = 'german-a1'
WHERE EXISTS (
  SELECT 1
  FROM "cards" c
  WHERE c."deck_id" = d."id"
    AND c."source_key" LIKE 'german-a1:%'
);
--> statement-breakpoint

UPDATE "decks" d
SET "starter_key" = 'tech-dev-essentials'
WHERE EXISTS (
  SELECT 1
  FROM "cards" c
  WHERE c."deck_id" = d."id"
    AND c."source_key" LIKE 'tech-dev-essentials:%'
);
--> statement-breakpoint

CREATE UNIQUE INDEX "decks_user_starter_key_unique"
ON "decks" USING btree ("user_id", "starter_key")
WHERE "decks"."starter_key" IS NOT NULL;