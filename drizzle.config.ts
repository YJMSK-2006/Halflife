import dns from "node:dns";
import { neonConfig } from "@neondatabase/serverless";
import WebSocket from "ws";
import { config } from "dotenv";
import { defineConfig } from "drizzle-kit";

config({ path: ".env.local", quiet: true });

dns.setDefaultResultOrder("ipv4first");
neonConfig.webSocketConstructor = WebSocket;

export default defineConfig({
  dialect: "postgresql",
  schema: "./lib/db/schema.ts",
  out: "./drizzle",
  dbCredentials: {
    url: process.env.DATABASE_URL!,
  },
  strict: true,
  verbose: true,
});