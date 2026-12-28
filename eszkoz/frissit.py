#!/usr/bin/env python3
"""A programok.json karbantartása a heti frissítéshez.
  python3 eszkoz/frissit.py lista            kiveszi a lejárt programokat, és kiírja a többit röviden
  python3 eszkoz/frissit.py felvesz uj.json  beolvasztja az új és módosult programokat, ellenőriz, ment
Az uj.json programok listája. Meglévő id-nél csak a megadott mezők változnak; {"id": "...", "torol": true} töröl.
Hibánál nem ment semmit, kiírja a javítandókat."""
import collections, datetime, json, pathlib, re, sys, unicodedata
from zoneinfo import ZoneInfo
F = pathlib.Path(__file__).resolve().parent.parent / 'programok.json'
MA = datetime.datetime.now(ZoneInfo('Europe/Budapest')).date().isoformat()
TIPUS = {'zene', 'szinhaz', 'cirkusz', 'buvesz', 'unnep', 'kiallitas', 'lovas', 'sport', 'hobbi'}
UNNEP = {'farsang', 'marcius15', 'husvet', 'majalis', 'gyereknap', 'punkosd', 'szentivan', 'aug20', 'szuret', 'tok', 'marton', 'mikulas', 'advent', 'szilveszter'}
MEZO = {'id', 'cim', 'tipus', 'hely', 'terkep', 'rovid', 'link', 'idopontok', 'tol', 'ig', 'megj', 'zarva', 'unnep', 'ag', 'nd', 'megye', 'leiras', 'kor', 'ar', 'ing', 'kint', 'kep', 'kepForras'}
def vege(e):
    return e.get('ig') or max([t[:10] for t in e.get('idopontok') or []] or [''])
def egyszeru(s):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
def datum(s, minta):
    try: return datetime.datetime.strptime(s, minta).strftime(minta) == s
    except (TypeError, ValueError): return False
def hibak(e):
    h = [f'hiányzik: {m}' for m in ('id', 'cim', 'tipus', 'hely', 'terkep', 'rovid', 'link') if not e.get(m)]
    if e.get('tipus') not in TIPUS: h.append('rossz tipus')
    if e.get('unnep') and e['unnep'] not in UNNEP: h.append('rossz unnep')
    if e.get('tipus') in ('lovas', 'sport', 'hobbi') and not e.get('ag'): h.append('hiányzik: ag')
    if 'nd' in e and not isinstance(e['nd'], str): h.append('az nd szöveg legyen')
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', e.get('id') or ''): h.append('rossz id')
    if not str(e.get('link', '')).startswith('https://'): h.append('a link https legyen')
    if e.get('kep') and (not e['kep'].startswith('https://') or e['kep'].split('?')[0].endswith('.svg')): h.append('rossz kep')
    if e.get('idopontok'):
        h += [f'rossz időpont: {t}' for t in e['idopontok'] if not (datum(t, '%Y-%m-%d') or datum(t, '%Y-%m-%d %H:%M'))]
    elif not (datum(e.get('tol'), '%Y-%m-%d') and datum(e.get('ig'), '%Y-%m-%d') and e['tol'] <= e['ig']): h.append('idopontok vagy tol és ig kell')
    h += [f'ismeretlen mező: {m}' for m in e if m not in MEZO]
    return h
def ment(j):
    F.write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n', 'utf8')
def main():
    j = json.loads(F.read_text('utf8'))
    regi = j['esemenyek']
    elo = [e for e in regi if vege(e) >= MA]
    if sys.argv[1:] == ['lista']:
        ment({**j, 'esemenyek': elo})
        for e in elo:
            mikor = f"{e['tol']}..{e['ig']}" if e.get('tol') else ', '.join(t for t in e['idopontok'] if t[:10] >= MA)
            print(e['id'], '|', e['cim'], '|', e['hely'], '|', mikor)
        print(f'Megmaradt: {len(elo)}, lejárt és kivéve: {len(regi) - len(elo)}')
        return
    if len(sys.argv) != 3 or sys.argv[1] != 'felvesz': sys.exit(__doc__)
    uj = json.loads(pathlib.Path(sys.argv[2]).read_text('utf8'))
    uj = uj['esemenyek'] if isinstance(uj, dict) else uj
    m = {e['id']: e for e in elo}
    cimek = {egyszeru(e['cim']): e['id'] for e in elo}
    baj, be, mod, ki = [], 0, 0, 0
    for u in uj:
        i = u.get('id', '')
        if u.get('torol'): ki += m.pop(i, None) is not None; continue
        if i in m:
            e = {**m[i], **u}
            if 'idopontok' in u and 'tol' not in u:
                for k in ('tol', 'ig'): e.pop(k, None)
            if 'tol' in u: e.pop('idopontok', None)
            mod += e != m[i]
        else:
            e, masik = u, cimek.get(egyszeru(u.get('cim', '')))
            if masik in m: baj.append(f'{i}: ilyen című program már van: {masik}, azt egészítsd ki')
            elif vege(u) and vege(u) < MA: baj.append(f'{i}: már lejárt')
            be += 1
        baj += [f'{i}: {x}' for x in hibak(e)]
        m[i] = e
    if len(m) < 10: baj.append('10-nél kevesebb program maradna')
    if baj: sys.exit('Nem mentettem, javítsd:\n' + '\n'.join(baj))
    v = list(m.values())
    ment({**j, 'frissitve': MA, 'esemenyek': v})
    print(f'Új: {be}, módosult: {mod}, törölve: {ki}, összesen: {len(v)}, képpel: {sum(bool(e.get("kep")) for e in v)}')
    print(', '.join(f'{k}: {n}' for k, n in collections.Counter(e['tipus'] for e in v).most_common()))
main()
