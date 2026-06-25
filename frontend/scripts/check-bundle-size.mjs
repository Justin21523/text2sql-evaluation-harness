import { readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';

const assetsDir = join(process.cwd(), 'dist', 'assets');
const maxChunkKb = Number(process.env.MAX_CHUNK_KB || 700);
const files = readdirSync(assetsDir).filter((file) => file.endsWith('.js') || file.endsWith('.css'));
const rows = files
  .map((file) => {
    const sizeKb = statSync(join(assetsDir, file)).size / 1024;
    return { file, sizeKb };
  })
  .sort((a, b) => b.sizeKb - a.sizeKb);

const oversized = rows.filter((row) => row.sizeKb > maxChunkKb);
for (const row of rows.slice(0, 12)) {
  console.log(`${row.sizeKb.toFixed(1).padStart(7)} KB  ${row.file}`);
}

if (oversized.length) {
  console.error(`Bundle size budget exceeded: ${oversized.length} chunks over ${maxChunkKb} KB`);
  process.exit(1);
}

console.log(`Bundle size budget passed: all chunks <= ${maxChunkKb} KB`);
