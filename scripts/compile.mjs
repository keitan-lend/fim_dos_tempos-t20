import { compilePack } from "@foundryvtt/foundryvtt-cli";
import { rm } from "node:fs/promises";
for (const p of ["aventuras", "itens", "efeitos"]) {
  await rm(`packs/${p}`, { recursive: true, force: true });
  await compilePack(`packs-src/${p}`, `packs/${p}`, { log: false });
  console.log("compilado:", p);
}
