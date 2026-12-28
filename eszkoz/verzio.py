#!/usr/bin/env python3
"""Kiadás-azonosító. Az index.html vagy az sw.js módosítása után, feltöltés előtt futtasd:
    python3 eszkoz/verzio.py
Beírja az azonosítót az index.html-be és a version.json-ba, ebből tudja az app, hogy van újabb kiadás.
A programok.json frissítéséhez nem kell."""
import hashlib, json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent
MINTA = re.compile(r"^const VERZIO = '[^']*';", re.M)
h = (R / 'index.html').read_text('utf8')
assert len(MINTA.findall(h)) == 1, 'nincs meg a VERZIO sor'
v = hashlib.sha1((MINTA.sub('', h) + (R / 'sw.js').read_text('utf8')).encode()).hexdigest()[:10]
(R / 'index.html').write_text(MINTA.sub(f"const VERZIO = '{v}';", h), 'utf8')
(R / 'version.json').write_text(json.dumps({'v': v}) + '\n', 'utf8')
print(v)
