// Permite instalar o site e abre a última versão guardada quando não há rede.
// Só trata da página de entrada: o resto (vídeos, imagens, canal de denúncias) vai sempre à rede.
const C='vv-pagina-1',R=new URL('./',self.location).href,I=new URL('index.html',R).href;
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('vv-pagina-')&&n!=C).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const u=e.request.url.split(/[?#]/)[0];if(e.request.mode!='navigate'||u!=R&&u!=I)return;
 e.respondWith(fetch(e.request.url,{cache:'no-cache',credentials:'same-origin'}).then(r=>r.redirected?fetch(e.request):r).then(r=>{if(r.ok&&!r.redirected){const c=r.clone();e.waitUntil(caches.open(C).then(k=>k.put(R,c)).catch(()=>{}))}return r}).catch(async x=>{const r=await caches.match(R);if(r)return r;throw x}))});
