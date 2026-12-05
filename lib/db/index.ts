
import dns from "node:dns";
import { neonConfig, Pool } from "@neondatabase/serverless";
import { drizzle } from "drizzle-orm/neon-serverless";
import WebSocket from "ws";

import * as schema from "./schema";

// Prefer IPv4 to avoid DNS resolution issues on some networks.
dns.setDefaultResultOrder("ipv4first");

// Use an explicit WebSocket implementation for Neon.
neonConfig.webSocketConstructor = WebSocket;

const url = process.env.DATABASE_URL;

if (!url && process.env.NEXT_PHASE !== "phase-production-build") {
  console.warn("[db] DATABASE_URL is not set");
}

const pool = new Pool({
  connectionString: url ?? "postgres://unset:unset@127.0.0.1:1/unset",
});

export const db = drizzle({ client: pool, schema });
export type Db = typeof db;
export { schema };
