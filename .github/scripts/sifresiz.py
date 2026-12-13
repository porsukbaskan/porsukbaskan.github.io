# Şifreli padel oyununu açıp index.html'i şifresiz oyunla değiştirir (uygulama simgesi, manifest ve çevrimdışı önbellek korunur).
import re, sys
kabuk = open('index.html', encoding='utf-8').read()
oyun = open(sys.argv[1], encoding='utf-8').read()
bas = kabuk[kabuk.index('<meta name="theme-color"'):kabuk.index('<style>')]
bas = bas.replace('<meta name="robots" content="noindex">\n', '')
ek = bas + "<script>if('serviceWorker' in navigator&&/^https?:$/.test(location.protocol))navigator.serviceWorker.register('sw.js').catch(()=>{});</script>\n"
for eski in ('<meta name="theme-color"', '<link rel="manifest"', '<link rel="icon"', '<link rel="apple-touch-icon"', '<meta name="apple-mobile-web-app', '<meta name="mobile-web-app'):
    oyun = re.sub(r'\s*' + re.escape(eski) + r'[^>]*>', '', oyun)
i = oyun.lower().index('</head>')
oyun = oyun[:i] + ek + oyun[i:]
open('index.html', 'w', encoding='utf-8').write(oyun)
print('tamam', len(oyun))
