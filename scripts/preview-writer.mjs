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
 * It writes nothing outside `public/previews/life/` and takes only JPEG bodies
 * under 2 MB. It checks the request's `Origin` and `Host` rather than only
 * answering with CORS headers: a cross-origin POST carrying a Blob is a
 * *simple* request, so the browser sends it with no preflight and the server
 * acts on it — CORS would only hide the reply. Without the Origin check any
 * page open in the contributor's browser while this runs could plant bytes in
 * a committed, publicly served asset directory. The Host check closes DNS
 * rebinding, which reaches a 127.0.0.1 bind regardless.
 */
import { createServer } from 'node:http';
import { writeFileSync, mkdirSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const outDir = resolve(root, 'public/previews/life');
mkdirSync(outDir, { recursive: true });

const ORIGIN = 'http://localhost:5173';
const HOSTS = new Set(['127.0.0.1:4199', 'localhost:4199']);
const SAFE = /^[a-z0-9][a-z0-9_-]{0,63}$/;   // the id becomes the file name
const LIMIT = 2 * 1024 * 1024;

let written = 0;

createServer((req, res) => {
  const cors = {
    'Access-Control-Allow-Origin': ORIGIN,
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'content-type',
  };
  if (req.headers.origin !== ORIGIN || !HOSTS.has(req.headers.host ?? '')) {
    res.writeHead(403, cors).end('forbidden');
    return req.destroy();
  }
  if (req.method === 'OPTIONS') return res.writeHead(204, cors).end();
  if (req.method !== 'POST') { res.writeHead(405, cors).end(); return req.destroy(); }

  const url = new URL(req.url, 'http://localhost');
  const name = url.searchParams.get('name') ?? '';
  if (!SAFE.test(name)) { res.writeHead(400, cors).end('bad name'); return req.destroy(); }

  const chunks = [];
  let size = 0;
  let stopped = false;   // 'end' can still fire after the limit replies; without
                         // this the second writeHead throws ERR_HTTP_HEADERS_SENT
  req.on('data', c => {
    if (stopped) return;
    size += c.length;
    if (size > LIMIT) { stopped = true; res.writeHead(413, cors).end(); req.destroy(); return; }
    chunks.push(c);
  });
  req.on('end', () => {
    if (stopped) return;
    const buf = Buffer.concat(chunks);
    // JPEG magic, so a wrong body cannot land as a .jpg
    if (buf[0] !== 0xff || buf[1] !== 0xd8) return res.writeHead(415, cors).end('not jpeg');
    writeFileSync(resolve(outDir, `${name}.jpg`), buf);
    written++;
    process.stdout.write(`\r${written} written — latest ${name}.jpg (${(buf.length / 1024).toFixed(0)} KB)   `);
    res.writeHead(204, cors).end();
  });
}).listen(4199, '127.0.0.1', () => console.log('preview-writer on http://127.0.0.1:4199 → public/previews/life/'));
