import { readdir, readFile, writeFile } from 'node:fs/promises';
import { join, relative } from 'node:path';
import { createHash } from 'node:crypto';
const root = new URL('../dist/angular-frontend/browser/', import.meta.url);
const files = await readdir(root, { recursive: true });
const names = files
  .filter(
    (name) =>
      /\.(js|css|woff2|json)$/.test(name) ||
      [
        'index.html',
        'assets/app_icon.png',
        'assets/avatar_login.webp',
        'assets/not_found.svg',
        'assets/sakura.png',
        'assets/girl.png',
      ].includes(name.replaceAll('\\', '/')),
  )
  .map((name) => '/' + name.replaceAll('\\', '/'));
const shellHash = createHash('sha256');
for (const name of [...names].sort()) {
  shellHash.update(name);
  shellHash.update(await readFile(new URL(name.slice(1), root)));
}
const hash = shellHash.digest('hex').slice(0, 16);
const script = `const CACHE='raiku-shell-${hash}';const ASSETS=${JSON.stringify(names)};
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(ASSETS)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('raiku-shell-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const url=new URL(e.request.url);if(e.request.method!=='GET'||url.origin!==self.location.origin||url.pathname.startsWith('/api/'))return;
 if(e.request.mode==='navigate'){e.respondWith(fetch(e.request).catch(()=>caches.open(CACHE).then(cache=>cache.match('/index.html'))));return;}
 if(ASSETS.includes(url.pathname))e.respondWith(caches.open(CACHE).then(async cache=>(await cache.match(url.pathname))||fetch(e.request)));
});`;
await writeFile(new URL('sw.js', root), script);
console.log('Offline shell: ' + names.length + ' assets');
