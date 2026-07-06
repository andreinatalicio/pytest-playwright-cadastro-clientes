import { rmSync } from "fs";
import path from "path";

export default function globalTeardown() {
  const db = process.env.E2E_DB;
  if (!db) return;

  const backendDir = path.resolve(process.cwd(), "..", "backend");
  for (const suffix of ["", "-journal", "-wal", "-shm"]) {
    rmSync(path.join(backendDir, db + suffix), { force: true });
  }
}
