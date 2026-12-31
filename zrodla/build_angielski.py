# Zadania z arkuszy CKE (arkusze.pl) -> angielski.json. Użycie: python3 build_angielski.py <folder z plikami txt z pdftotext -layout>
import re, sys, json, os, glob
KEYFIX = {'p2024-6.4': 'A', 'p2025-9.3': 'A', 'p2026-9.3': 'C', 'r2025-7.3': 'C'}  # wiersze klucza złamane w PDF
W = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
sys.path.insert(0, here)
from angielski_dane import EXPL, FILL, DRILLS, WRITE, OPEN
import dwujezyczny_dane as DJ
Q, TXT, warn = [], {}, []

def lines(f):
    out = []
    for l in open(f, encoding='utf8'):
        l = re.sub(r'\s+', ' ', l).strip(); l = re.sub(r'(?:[._…]\s?){4,}', '… ', l).strip()
        if not l or re.search(r'Więcej arkuszy|^Strona \d|^[A-Z]{4}-[PRD]\d(-|_)|^Źródło|^Brudnopis', l): continue
        out.append(l)
    return out
def para(ls):  # składa złamane wiersze w akapity
    if not ls: return ''
    m = max(map(len, ls)); out = ['']
    for l in ls:
        if out[-1] and len(last) < .8 * m and re.search(r'[.!?”":]$', last) and not re.match(r'[a-z]', l): out.append('')
        out[-1] = (out[-1] + ' ' + l).strip(); last = l
    return '\n'.join(re.sub(r'\s*…(\s*…)+', ' …', p) for p in out)
def gaps(s): return re.sub(r'(?<![\d.])(\d{1,2}\.\d)\.?\s*(\([A-Z]+\))?\s*…', lambda m: f'[[{m[1]}]]' + (' ' + m[2] if m[2] else ''), s)
STOP = re.compile(r'^(PRZENIEŚ|Tekst \d|W zadaniach|Uzupełnij|Przeczytaj)')

for lv, nm in (('p', 'podstawowa'), ('r', 'rozszerzona')):
  for y in range(2023, 2027):
    f = f'{W}/a{lv}{y}-jezyk-angielski-{y}-maj-matura-{nm}'
    key = {}
    for l in open(f + '-odpowiedzi.txt', encoding='utf8'):
        m = re.match(r'\s*(\d+\.\d)\.', l); n = re.search(r'\b([A-F])\s+[A-F]\s*$', l)
        if m and n: key.setdefault(m[1], n[1])
    key.update({k.split('-')[1]: v for k, v in KEYFIX.items() if k.startswith(f'{lv}{y}-')})
    ls = lines(f + '.txt'); url = f'https://arkusze.pl/matura-jezyk-angielski-{y}-maj-poziom-{"podstawowy" if lv == "p" else "rozszerzony"}/'
    base = dict(src=f'Angielski {"podstawa" if lv == "p" else "rozszerzenie"} {y}', url=url, lv=lv, lvl=1 if lv == 'p' else 2)
    tasks, cur = {}, None
    for l in ls:
        m = re.match(r'Zadanie (\d+)\. \(0', l)
        if m: cur = tasks.setdefault(int(m[1]), []); continue
        if l == 'CZYSTOPIS' or l.startswith('BRUDNOPIS'): cur = None
        if cur is not None: cur.append(l)
    def add(nr, **k):
        q = {'id': f'en{lv}{y}-{nr}', 'nr': nr, **base, **k}
        if q['type'] == 'abcd':
            if nr not in key: warn.append(f'{lv}{y} {nr} brak klucza'); return
            q['a'] = 'ABCDEF'.index(key[nr])
            if q['a'] >= len(q['opts']): warn.append(f'{lv}{y} {nr} klucz poza opcjami {q["opts"]}'); return
        q.setdefault('sol', EXPL.get(f'{lv}{y}-{nr}') or 'Odpowiedź z klucza CKE. Znajdź w tekście zdanie, które ją potwierdza.')
        Q.append(q)
    def opts(ls):  # wiersze zaczynające się od A. B. ... aż do STOP
        o = []
        for l in ls:
            if STOP.match(l): break
            if re.match(r'[A-F]\. ', l) and l[0] == 'ABCDEF'[len(o)]: o.append(l[3:])
            elif o: o[-1] += ' ' + l
        return o
    def items(ls):  # [(nr, treść, opcje)]
        idx = [i for i, l in enumerate(ls) if re.match(r'\d+\.\d\.( |$)', l)]; r = []
        for a, b in zip(idx, idx[1:] + [len(ls)]):
            seg = ls[a:b]; k = next((i for i, l in enumerate(seg) if l.startswith('A. ')), None)
            nr = re.match(r'(\d+\.\d)', seg[0])[1]
            if k is None: continue
            st = [seg[0][len(nr) + 1:].strip()] + seg[1:k]
            r.append((nr, [x for x in st if x], opts(seg[k:]), a))
        return r
    def text(id, ls, title=None):
        src = [l for l in ls if l.startswith('Na podstawie')]; ls = [l for l in ls if not re.match(r'Na podstawie|PRZENIEŚ|Źródła|zgodnie z polec|z poleceniami|[-_… ]+$|Tekst \d\.?$', l)]
        if title is None:
            title = []
            while ls and ls[0].upper() == ls[0] and re.search('[A-Z]{3}', ls[0]): title.append(ls.pop(0))
            title = ' '.join(title)
        TXT[id] = {'t': title, 'b': gaps(para(ls)), 's': ' '.join(src)}
        return id
    def body(t):  # pomija polecenie (polskie)
        i = 0
        for j, l in enumerate(t[:14]):
            if re.search(r'[ąęłśżźćńó]', l) and not re.search(r'[a-z] (the|was|is|of) ', l) or re.match(r'(jedną z liter|z liter|tekst\.|poleceniami\.|z poleceniami|wpisywanych|liter)', l) or re.search('Zakreśl|Uwaga|poprawność', l): i = j + 1
        return t[i:]
    T = 4 if lv == 'p' else 4
    if lv == 'p':
        t = body(tasks[4]); i = next(j for j, l in enumerate(t) if l.startswith('4.1.'))
        head = t[:i]; k = [j for j, l in enumerate(head) if re.match(r'[A-F]\. ', l)]
        heads = []
        for l in head[:k[-1] + 1]:
            if re.match(r'[A-F]\. ', l): heads.append(l[3:])
            else: heads[-1] += ' ' + l
        rest = head[k[-1] + 1:]; title = ' '.join(rest)
        seg = {}; c = None
        for l in t[i:]:
            m = re.match(r'(4\.\d)\.\s*(.*)', l)
            if m: c = seg.setdefault(m[1], []); l = m[2]
            if l and not re.match('PRZENIEŚ|Na podstawie', l): c.append(l)
        for nr, x in seg.items(): add(nr, topic='Nagłówki', type='abcd', q=para(x) + '\nWybierz nagłówek dla tej części tekstu.', opts=heads, h=title)
        TG, TM, TD, TS = 7, 6, 8, 9
    else:
        t = body(tasks[4]); s = '\n'.join(t); s = re.sub(r'^(.+)\n(4\.\d\.)\n(.+)$', r'\2 \1 \3', s, flags=re.M); t = s.split('\n')
        a = next(j for j, l in enumerate(t) if l.startswith('4.1.')); e = next(j for j, l in enumerate(t) if l.startswith('A. '))
        intro = 'In which paragraph does the author' + (' mention' if any(l.endswith('author mention') for l in t) else '')
        qs = {}; c = None; tail = []
        for l in t[a:e]:
            m = re.match(r'(4\.\d)\.\s*(.*)', l)
            if m: c = m[1]; qs[c] = m[2]
            elif l.upper() == l: tail.append(l)
            else: qs[c] += ' ' + l
        b = t[e:]; TXT[f'r{y}-4'] = {'t': ' '.join(tail), 'b': '', 's': ' '.join(l for l in b if l.startswith('Na podst'))}
        ps = opts([l for l in b if not l.startswith('Na podst')]); TXT[f'r{y}-4']['b'] = '\n'.join(f'{"ABCD"[i]}. {p}' for i, p in enumerate(ps))
        if len(ps) != 4: warn.append(f'r{y} 4 akapity {len(ps)}')
        for nr, x in qs.items(): add(nr, topic='Czytanie', type='abcd', p=f'r{y}-4', q=f'{intro} {x}', opts=['Akapit A', 'Akapit B', 'Akapit C', 'Akapit D'])
        TG, TM, TD, TS = 5, 6, None, None
        full = tasks[6]; two = [i for i, l in enumerate(full) if re.match(r'Tekst 2', l)]
        if f'r{y}' in OPEN:
            e2 = next(i for i in range(two[0], len(full)) if re.match(r'Uzupełnij|6\.5', full[i])); text(f'r{y}-6b', full[two[0] + 1:e2])
    # brakujące zdania
    t = body(tasks[TG]); k = max(j for j, l in enumerate(t) if l.startswith('A. ')); op = opts(t[k:]); id = text(f'{lv}{y}-{TG}', t[:k])
    for nr in re.findall(r'\[\[(\d\.\d)\]\]', TXT[id]['b']): add(nr, topic='Luki w tekście', type='abcd', p=id, q=f'Które zdanie pasuje do luki {nr}?', opts=op)
    # czytanie z wyborem odpowiedzi
    t = body(tasks[TM]); it = items(t); start = 0; pid = None
    for nr, st, op, a in it:
        seg = t[start:a]
        if start == 0 or any(re.match('Tekst 2', l) for l in seg):
            if start: seg = seg[next(i for i, l in enumerate(seg) if l.startswith('Tekst 2')):]
            seg = [l for l in seg if not re.match(r'W zadaniach|tekstu\. Zakreśl|zgodną z treścią', l)]; pid = text(f'{lv}{y}-{TM}' + ('b' if start else ''), seg)
        start = a + 1
        add(nr, topic='Czytanie', type='abcd', p=pid, q=' '.join(st), opts=op)
    if lv == 'p':
        for n, top in ((8, 'Dialogi'), (9, 'Słownictwo i sens')):
            for nr, st, op, a in items(tasks[n]):
                add(nr, topic=top, type='abcd', bus=1, q=re.sub(r'(^|\n)[•] ?', r'\1', '\n'.join(re.sub(r'^\W ', '• ', x) for x in st)).replace(' …', ' ____').replace('… ', '____ ').replace('…', '____') + ('\nWybierz brakującą wypowiedź.' if n == 8 else '\nWybierz opcję, która pasuje do obu zdań.' if len(op[0].split()) == 1 and len(st) > 1 else '\nKtóra opcja najlepiej oddaje sens?'), opts=op)
        fn = 10
    else:
        t = body(tasks[7]); ci = next(j for j, l in enumerate(t) if re.match(r'7\.1\. 7\.2\.', l)); id = text(f'r{y}-7', t[:ci]); col = {}; heads = []
        for l in t[ci:]:
            if re.match(r'7\.\d\. 7\.', l): heads = re.findall(r'7\.\d', l)
            elif re.match(r'[A-D]\. ', l):
                for h, w in zip(heads, re.split(r'(?:^| )[A-D]\. ', l)[1:]): col.setdefault(h, []).append(w.strip())
        for nr, op in sorted(col.items()): add(nr, topic='Gramatyka i słówka', type='abcd', p=id, q=f'Wybierz słowo do luki {nr}.', opts=op)
        fn = 8
    # luki do wpisania w tekście
    t = [l for l in tasks[fn] if not l.startswith('Uwaga') and not re.search(r'nie pasuj', l)]; t = body(t); box = ''
    if re.fullmatch(r'[a-z ]+', t[0]): box = t.pop(0)
    id = text(f'{lv}{y}-{fn}', t)
    for nr in re.findall(r'\[\[(\d+\.\d)\]\]', TXT[id]['b']):
        ac, ex = FILL[f'{lv}{y}-{nr}']; m = re.search(re.escape(f'[[{nr}]]') + r' \(([A-Z]+)\)', TXT[id]['b'])
        add(nr, topic='Wpisz słowo', type='in', p=id, a=ac.split('/'), sol=ex, q=f'Uzupełnij lukę {nr} jednym wyrazem.' + (f'\nPrzekształć: {m[1]}' if m else '') + (f'\nWyrazy do wyboru: {", ".join(box.split())}' if box else ''))
    # parafrazy i tłumaczenia przepisane ręcznie z arkuszy
    for nr, (qq, ac, ex) in ((k.split('-')[1], v) for k, v in FILL.items() if k.startswith(f'{lv}{y}-') and len(v) == 3):
        add(nr, topic='Przekształć zdanie', type='in', bus=1, q=qq, a=ac.split('/'), sol=ex)
    for nr, qq, ex in OPEN.get(f'{lv}{y}', []): add(nr, topic='Czytanie', type='open', p=f'r{y}-6b', q=qq, sol=ex)
    for nr, qq, ex in WRITE[f'{lv}{y}']: add(nr, topic='Pisanie', type='open', q=qq, sol=ex, pts=12 if lv == 'p' else 13, w=[int(n) for n in re.search(r'(\d+)–(\d+) słów', qq).groups()])
for lv, top, bl in DRILLS + [('d', t, b) for t, b in DJ.DRILLS]:
    for i, l in enumerate(x for x in bl.strip().split('\n') if x.strip()):
        q, *o, ex = l.split('|'); n = len(Q)
        assert len(o) in (3, 4), l
        r = (i * 7 + len(q)) % len(o); a = o[0]; o = o[1:]; o.insert(r, a)
        key = re.sub(r'\W+', '', top.lower())[:12]
        Q.append(dict(id=f'end{lv}-{key}-{i+1}', src='Ćwiczenie w stylu matury', nr=str(i + 1), url='', lv=lv, lvl={'p': 1, 'r': 2, 'd': 3}[lv], topic=top, type='abcd', bus=1, dr=1, q=q, opts=o, a=r, sol=ex))
# matura dwujęzyczna: polecenia po angielsku, inny układ zadań
KEYD = {'2023': 'DCBA EBDA EDBA CBDAD', '2024': 'DDBC DFBC CBDE ACBAB', '2025': 'CDCB DEBF BCAD BDBAC', '2026': 'CBDA CEDA DEBC BAACC'}
for y, kk in KEYD.items():
    key = {f'{t}.{i+1}': c for t, g in zip((4, 5, 6, 7), kk.split()) for i, c in enumerate(g)}
    ls = lines(f'{W}/ad{y}-jezyk-angielski-{y}-maj-matura-dwujezyczna.txt'); T = {}; cur = None
    base = dict(src=f'Angielski dwujęzyczna {y}', url=f'https://arkusze.pl/matura-jezyk-angielski-{y}-maj-poziom-dwujezyczny/', lv='d', lvl=3)
    for l in ls:
        m = re.match(r'TASK (\d+)\. \(0', l)
        if m: cur = T.setdefault(int(m[1]), []); continue
        if cur is not None and not re.match('TRANSFER YOUR', l): cur.append(l)
    def add(nr, **k):
        q = {'id': f'end{y}-{nr}', 'nr': nr, **base, **k}
        if q['type'] == 'abcd': q['a'] = 'ABCDEF'.index(key[nr]); q['sol'] = DJ.EXPL[f'{y}-{nr}']; assert q['a'] < len(q['opts']), nr
        Q.append(q)
    ix = lambda t, p, a=0: next(i for i in range(a, len(t)) if re.match(p, t[i]))
    def text(id, t):
        t = list(t); title = []; note = []; src = ''
        while t[0].upper() == t[0] and re.search('[A-Z]{2}', t[0]): title.append(t.pop(0))
        k = next((i for i, l in enumerate(t) if l.startswith('Adapted from')), len(t)); src = ' '.join(t[k:k+1]); note = [l for l in t[k+1:] if l.startswith('*')]; t = t[:k]
        parts = [[]]
        for l in t:  # luka w osobnym wierszu to brakujący akapit
            if re.fullmatch(r'5\.\d\.? ?…', l): parts += [[l], []]
            else: parts[-1].append(l)
        TXT[id] = {'t': ' '.join(title), 'b': gaps('\n'.join(para(p) for p in parts + [note] if p)), 's': src}
        return id
    def opts(t):
        o = []
        for l in t:
            if re.match(r'[A-F]\. ', l) and len(o) < 6 and l[0] == 'ABCDEF'[len(o)]: o.append(l[3:])
            elif o: o[-1] += ' ' + l
        return o
    t = T[4]; a, b = ix(t, 'Text 1$'), ix(t, 'Text 2$'); q1 = ix(t, 'For questions 4'); qe = ix(t, 'Based on the text', b)
    p1, p2 = text(f'd{y}-4', t[a+1:q1]), text(f'd{y}-4b', t[b+1:qe])
    st = [ix(t, rf'4\.{i}\. ', q1 + 1) for i in range(1, 5)] + [b]
    for i in range(4):
        seg = t[st[i]:st[i+1]]; k = ix(seg, r'A\. ')
        add(f'4.{i+1}', topic='Czytanie', type='abcd', p=p1, q=' '.join(seg[:k])[5:], opts=opts(seg[k:]))
    for nr, qq, ex in DJ.OPEN[y]: add(nr, topic='Czytanie', type='open', p=p2, q=qq, sol=ex)
    cap = lambda t: next(i for i, l in enumerate(t) if l.upper() == l and re.search('[A-Z]{3}', l))
    t = T[5]; t = t[cap(t):]; k = ix(t, 'Adapted from'); id = text(f'd{y}-5', t[:k+1]); op = opts(t[k+1:]); assert len(op) == (5 if y in ('2023', '2026') else 6), (y, len(op))
    for i in range(1, 5): add(f'5.{i}', topic='Luki w tekście', type='abcd', p=id, q=f'Który fragment pasuje do luki 5.{i}?', opts=op)
    t = T[6]; t = t[cap(t):]; id = f'd{y}-6'; k = ix(t, 'A\\. '); e = ix(t, 'Adapted from'); ps = opts(t[k:e]); assert len(ps) == 5, y
    TXT[id] = {'t': ' '.join(t[:k]), 'b': '\n'.join(f'{"ABCDE"[i]}. {p}' for i, p in enumerate(ps)), 's': t[e]}
    for i, x in enumerate(DJ.PARA[y][1], 1): add(f'6.{i}', topic='Czytanie', type='abcd', p=id, q=f'{DJ.PARA[y][0]} {x}', opts=['Akapit ' + c for c in 'ABCDE'])
    t = T[7]; t = t[cap(t):]; k = ix(t, r'7\.1\. 7\.2\.'); id = text(f'd{y}-7', t[:k]); col = {}
    for l in t[k:]:
        if re.match(r'7\.\d\. 7\.', l): heads = re.findall(r'7\.\d', l)
        elif re.match(r'[A-D]\. ', l):
            for h, w in zip(heads, re.split(r'(?:^| )[A-D]\. ', l)[1:]): col.setdefault(h, []).append(w.strip())
    for nr, op in sorted(col.items()): assert len(op) == 4; add(nr, topic='Gramatyka i słówka', type='abcd', p=id, q=f'Wybierz słowo do luki {nr}.', opts=op)
    t = T[8]; id = text(f'd{y}-8', t[cap(t):]); body = TXT[id]['b']
    for i in range(1, 5):
        nr = f'8.{i}'; ac, ex = DJ.FILL[f'{y}-{nr}']; m = re.search(re.escape(f'[[{nr}]]') + r' \(([A-Z]+)\)', body); assert f'[[{nr}]]' in body and bool(m) == (y in ('2023', '2026')), (y, nr)
        add(nr, topic='Wpisz słowo', type='in', p=id, a=ac.split('/'), sol=ex, q=f'Uzupełnij lukę {nr} jednym wyrazem.' + (f'\nPrzekształć: {m[1]}' if m else ''))
    lim = {'2023': 'pięciu', '2024': 'pięciu'}.get(y, 'sześciu')
    for i in range(1, 6): qq, ac, ex = DJ.FILL[f'{y}-9.{i}']; add(f'9.{i}', topic='Przekształć zdanie', type='in', bus=1, q=qq, a=ac.split('/'), sol=ex + f' Limit: do {lim} wyrazów.')
    for nr, qq, ex in DJ.WRITE[y]: add(nr, topic='Pisanie', type='open', q=qq, sol=ex, pts=15, w=[300, 350])
for i, l in enumerate(DJ.TRANS.strip().split('\n')):
    q, ac, ex = l.split('|'); Q.append(dict(id=f'endd-trans-{i+1}', src='Ćwiczenie w stylu matury', nr=str(i + 1), url='', lv='d', lvl=3, topic='Krótkie transformacje', type='in', bus=1, dr=1, q=q.replace('\\n', '\n'), a=ac.split('/'), sol=ex))
ids = [q['id'] for q in Q]; assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
for q in Q:
    if q['type'] == 'abcd' and (len(set(q['opts'])) != len(q['opts']) or min(map(len, q['opts'])) == 0): warn.append('opcje ' + q['id'])
from angielski_dane import NAUKA
F = []
for l in open(os.path.dirname(os.path.abspath(__file__)) + '/slowka.txt', encoding='utf8'):
    p = l.strip().split('|')
    if l[0] == '@': F.append({'id': p[0][1:], 'lv': p[1], 't': p[2], 'i': []})
    elif len(p) == 3 and all(p): F[-1]['i'].append(p)
    else: raise SystemExit('slowka.txt: ' + l)
json.dump({'fiszki': F, 'q': Q, 'txt': TXT, 'nauka': [{'id': a, 't': b, 'lv': c, 'i': d} for a, b, c, d in NAUKA + [(a, b, 'd', d) for a, b, d in DJ.NAUKA]]}, open(root + '/angielski.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
from collections import Counter
print(len(Q), Counter((q['lv'], q['topic']) for q in Q)); print(*warn, sep='\n')
print(sum(len(f['i']) for f in F), 'słówek', len(F), 'talii')
print({q['src'] + ' ' + str(sum(x['src'] == q['src'] for x in Q)) for q in Q})
