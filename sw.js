const CACHE='mhw-ruta-6.10.0';
const CORE=['./index.html','./world-610.js','./wilds-610.js','./manifest.webmanifest','./icon-192.png','./icon-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('mhw-ruta-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==self.location.origin)return;if(r.mode==='navigate'){e.respondWith(fetch(r).then(resp=>{if(!resp.ok)throw Error('Navigation unavailable');return resp;}).catch(()=>caches.match('./index.html')));return;}if(CORE.some(p=>new URL(p,self.registration.scope).href===u.href))e.respondWith(caches.match(r).then(c=>c||fetch(r)));});
