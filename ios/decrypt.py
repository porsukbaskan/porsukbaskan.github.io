# Şifreli oyunu (index.html) uygulamaya koymak için açar. Kullanım: python3 decrypt.py index.html Game/index.html ŞİFRE
import base64, re, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
src, out, pw = sys.argv[1:4]
h = open(src, encoding='utf-8').read()
m = re.search(r"const D=\{salt:'([^']+)',iv:'([^']+)',it:(\d+),ct:'([^']+)'\}", h)
if not m:  # oyun artık şifresiz: olduğu gibi kopyala
    open(out, 'w', encoding='utf-8').write(h); print('ok (şifresiz)'); sys.exit(0)
salt, iv, it, ct = base64.b64decode(m[1]), base64.b64decode(m[2]), int(m[3]), base64.b64decode(m[4])
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=it).derive(pw.encode())
open(out, 'wb').write(AESGCM(key).decrypt(iv, ct, None))
print('ok')
