// 앱 설치용 서비스 워커: 아무것도 저장(캐시)하지 않아요. 늘 서버에서 최신 파일을 받아요.
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',()=>{});
