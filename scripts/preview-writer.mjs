/**
 * Receives rendered card thumbnails and writes them into `public/previews/life/`.
 *
 *   node scripts/preview-writer.mjs          # then open /shoot-previews.html
 *
 * The repository has no headless GL and no browser automation, so the pictures
 * are rendered by the same three.js the app itself uses, in a real browser, and
 * posted here. A **contributor-side** tool: it runs when the models change, its
 * output is committed, and nothing here reaches visitors.
 *
 * It accepts connections from the Vite dev server's origin only, writes nothing
 * outside `public/previews/life/`, and takes only JPEG bodies under 2 MB.
 */
import { createServer } from 'node:http';
import { writeFileSync, mkdirSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const outDir = resolve(root, 'public/previews/life');
mkdirSync(outDir, { recursive: true });

const ORIGIN = 'http://localhost:5173';
const SAFE = /^[a-z0-9][a-z0-9_-]{0,63}$/;   // the id becomes the file name
const LIMIT = 2 * 1024 * 1024;

let written = 0;

createServer((req, res) => {
  const cors = {
    'Access-Control-Allow-Origin': ORIGIN,
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'content-type',
  };
  if (req.method === 'OPTIONS') return res.writeHead(204, cors).end();
  if (req.method !== 'POST') return res.writeHead(405, cors).end();

  const url = new URL(req.url, 'http://localhost');
  const name = url.searchParams.get('name') ?? '';
  if (!SAFE.test(name)) return res.writeHead(400, cors).end('bad name');

  const chunks = [];
  let size = 0;
  req.on('data', c => {
    size += c.length;
    if (size > LIMIT) { res.writeHead(413, cors).end(); req.destroy(); return; }
    chunks.push(c);
  });
  req.on('end', () => {
    const buf = Buffer.concat(chunks);
    // JPEG magic, so a wrong body cannot land as a .jpg
    if (buf[0] !== 0xff || buf[1] !== 0xd8) return res.writeHead(415, cors).end('not jpeg');
    writeFileSync(resolve(outDir, `${name}.jpg`), buf);
    written++;
    process.stdout.write(`\r${written} written — latest ${name}.jpg (${(buf.length / 1024).toFixed(0)} KB)   `);
    res.writeHead(204, cors).end();
  });
}).listen(4199, '127.0.0.1', () => console.log('preview-writer on http://127.0.0.1:4199 → public/previews/life/'));
