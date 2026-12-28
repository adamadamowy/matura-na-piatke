# Buduje wersję instalowaną na iPhonie (PWA) w głównym folderze, gdzie leżą już img/ i ikony:
# python3 zrodla/build_iphone.py <katex/dist> <folder fontów> .
import sys, os, shutil, re, hashlib, json
K, FN, O = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__))
os.makedirs(O + '/lib/fonts', exist_ok=True)
shutil.copy(H + '/questions.json', O)
shutil.copy(K + '/katex.min.js', O + '/lib')
css = re.sub(r',url\([^)]*\.(?:woff|ttf)\) format\("[^"]*"\)', '', open(K + '/katex.min.css').read())
open(O + '/lib/katex.min.css', 'w').write(css)
for f in set(re.findall(r'fonts/([^)]+\.woff2)', css)): shutil.copy(f'{K}/fonts/{f}', O + '/lib/fonts')
LAT = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'
c = ''
for fam, d, ws in (('Baloo 2', 'baloo-2', (600, 700, 800)), ('Nunito', 'nunito', (400, 600, 700, 800))):
    for w in ws:
        for sub, r in (('latin-ext', 'U+0100-02BA,U+1E00-1E9F,U+20A0-20AB,U+2C60-2C7F'), ('latin', LAT)):
            n = f'{d}-{sub}-{w}-normal.woff2'; shutil.copy(f'{FN}/{d}/package/files/{n}', O + '/lib/fonts')
            c += f"@font-face{{font-family:'{fam}';font-weight:{w};font-display:swap;src:url(fonts/{n}) format('woff2');unicode-range:{r}}}\n"
open(O + '/lib/fonts.css', 'w').write(c)
s = open(H + '/index.html').read()
def r(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
s = re.sub(r'<meta name="claude:search"[^>]*>\n', '', s)
r(re.search(r'<link rel="stylesheet" href="https://fonts[^>]*>', s)[0], '<link rel="stylesheet" href="lib/fonts.css">\n<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-192.png">\n<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Matura"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="theme-color" content="#2f43e0">\n<meta name="description" content="Nauka do matury z polskiego, matematyki i angielskiego. Działa bez internetu.">')
r('https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.css', 'lib/katex.min.css')
r('https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.js', 'lib/katex.min.js')
r('<p class="mut" id="sync"', '${standalone?"":`<h2>Zainstaluj na iPhonie</h2><p>W Safari stuknij Udostępnij, a potem „Do ekranu początkowego”.</p>`}<h2>Wyślij kolegom</h2><button class="big" id="share">Udostępnij aplikację</button><p class="mut" id="sync"')
r("const KEY='matura-v1';", "const KEY='matura-v1',standalone=navigator.standalone||matchMedia('(display-mode: standalone)').matches;\nif('serviceWorker' in navigator){const had=navigator.serviceWorker.controller;navigator.serviceWorker.register('sw.js');\n navigator.serviceWorker.addEventListener('controllerchange',()=>{if(had&&!ses)location.reload()})}\nnavigator.storage?.persist?.();")
r("else if(b.id==='next')next();", "else if(b.id==='next')next();\n else if(b.id==='share'){const url=location.href.split(/[?#]/)[0];if(navigator.share)navigator.share({title:'Matura na piątkę',text:'Zadania maturalne z polskiego, matmy i angielskiego ze streakiem',url}).catch(()=>{});else navigator.clipboard?.writeText(url).then(()=>{b.textContent='Link skopiowany'},()=>{b.textContent=url})}")
open(O + '/index.html', 'w').write(s)
json.dump({'name': 'Matura na piątkę', 'short_name': 'Matura', 'lang': 'pl', 'start_url': './', 'scope': './', 'display': 'standalone', 'background_color': '#2f43e0', 'theme_color': '#2f43e0', 'icons': [{'src': f'icon-{n}.png', 'sizes': f'{n}x{n}', 'type': 'image/png'} for n in (192, 512)]}, open(O + '/manifest.webmanifest', 'w'), ensure_ascii=False)
fs = sorted(os.path.relpath(os.path.join(d, f), O) for d, x, ff in os.walk(O) for f in ff if f not in ('sw.js', '.nojekyll', '.gitignore') and not {'.git', 'zrodla'} & set(d.split(os.sep)) and f != 'README.md')
v = hashlib.sha256(b''.join(open(f'{O}/{f}', 'rb').read() for f in fs)).hexdigest()[:10]
open(O + '/.nojekyll', 'w').close()
open(O + '/sw.js', 'w').write(f"""// Zapisuje całą aplikację w telefonie, żeby działała bez internetu.
const V='matura-{v}',F={json.dumps(['./'] + fs)};
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(u=>new Request(u,{{cache:'reload'}})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('matura-')&&x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{{if(e.request.method==='GET')e.respondWith(caches.open(V).then(c=>c.match(e.request,{{ignoreSearch:true}})).then(r=>r||fetch(e.request)))}});
""")
print(len(fs), 'plików', v)
