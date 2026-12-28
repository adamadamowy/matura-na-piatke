# Buduje polski.json: python3 zrodla/build_polski.py <folder z tekstami arkuszy>
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from polski_dane import *
W0 = sys.argv[1]; SUP = str.maketrans('123456789', '¹²³⁴⁵⁶⁷⁸⁹')
def part(ls, a, b, k='p'):
    r, brk, pg = [], False, 0
    for l in ls[a - 1:b]:
        s = re.sub(r'\s+', ' ', l).strip().replace('ǳ', 'dz').replace('ĳ', 'ij')
        if re.match(r'Więcej arkuszy|Strona \d|MPOP|\d+ z \d+$', s) or re.fullmatch(r'[._ ]+', s): brk = True
        elif s or not brk: r.append([len(l) - len(l.lstrip()), s, pg := pg + brk]); brk = False
    while r and not r[0][1]: r.pop(0)
    while r and not r[-1][1]: r.pop()
    if k == 'v':
        last = [i for i, x in enumerate(r) if x[1]]
        r = [x for i, x in enumerate(r) if x[1] or r[min(j for j in last if j > i)][2] == x[2]]
        o = [re.sub(r'(?<=[^\W\d_])[1-9](?=\W|$)', '', s) for _, s, _ in r]
        return re.sub(r'\n{2,}', '\n\n', '\n'.join(o))
    r = [x for x in r if x[1]]; lo = {p: min(i for i, _, g in r if g == p) for p in {x[2] for x in r}}; out = ''
    if k == 'b':
        t = ' '.join(s for _, s, _ in r); t = re.sub(r'^8 6 ', '(6) ', t); t = re.sub(r' (7|8|9|10|11|12|13) (?=[A-ZŻŹ])', r' (\1) ', t)
        return t.replace('„Piołun”1', '„Piołun”')
    for i, s, g in r:
        if k == 'n':
            new = bool(re.match(r'\d( |$)', s)) and not out.endswith('|')
            out += ('\n' if new and out else '' if out.endswith('|') else ' ' if out else '') + s + ('|' if re.fullmatch(r'\d', s) else '')
        elif k == 'd':
            head = re.fullmatch(r'[A-ZĄĆĘŁŃÓŚŹŻ]{3,}( \(.*\))?:?', s) or s == '[…]' or s.startswith('uderza się') or s == 'Eugenia umiera.'
            out += ('\n' if out and (head or out.endswith('|')) else ' ' if out else '') + s + ('|' if head else '')
        else: out += ('\n' if out and i > lo[g] + 1 else ' ' if out else '') + s
    out = out.replace('|\n', '\n').replace('|', '\n' if k == 'd' else ' ')
    if k == 'n': return '\n\n' + re.sub(r'(?m)^\d ', lambda m: m[0][0].translate(SUP) + ' ', out).replace('  ', ' ')
    if k == 'd': return re.sub(r'(?<=[^\W\d_])[1-9](?=\W|$)', '', out)
    return re.sub(r'(?<=[^\W\d_]|[”»])([1-9])(?=[\s.,;:)!?”]|$)', lambda m: m[0].translate(SUP), out)
txt, q = {}, []
for y, d in TXT.items():
    ls = open(f'{W0}/pp{y}-jezyk-polski-{y}-maj-matura-podstawowa.txt').read().replace('\f', '').split('\n')
    for k, (t, s, ps) in d.items():
        txt[f'pl{y}-{k}'] = {'t': t, 'b': ''.join(p if isinstance(p, str) else part(ls, *p) for p in ps).strip(), 's': s}
for v in txt.values():
    if '\n¹ ' not in v['b']: v['b'] = re.sub('[¹²³⁴⁵⁶⁷⁸⁹]', '', v['b'])
# przykładowe odpowiedzi CKE
key, y = {}, 0
for l in open(W0 + '/keyspl.txt'):
    if m := re.match(r'######## (\d{4})', l): y = int(m[1]); continue
    if m := re.match(r'## ([\d.]+?)\.? (.*)', l):
        t = re.sub(r'(\d W niniejszym dokumencie.*)', '', re.sub(r'Więcej arkuszy znajdziesz na stronie: ?arkusze\.pl ?', '', m[2]))
        b = [x.strip() for x in t.split('•') if x.strip()]
        if len(b) > 1 and not re.search(r'[.\]?!”]$', b[-1]): b.pop()
        key[(y, m[1])] = b
url = lambda y: f'https://arkusze.pl/matura-jezyk-polski-{y}-maj-poziom-podstawowy/'
for r in Z:
    y, nr, top, p, bk, stem, d = r[:7]; x = {'id': f'pl{y}-{nr.replace(" ", "")}', 'nr': nr, 'src': f'Polski {y}', 'url': url(y), 'lvl': 2, 'topic': top, 'q': stem}
    if p: x['p'] = '+'.join(f'pl{y}-{k}' for k in p.split('+')); x['g'] = f'pl{y}-' + ('t' if p[0] == 't' else re.sub(r'\D', '', p))
    if bk: x['bk'] = bk
    if isinstance(d, int):
        k = KL.get((y, nr)) or key[(y, nr)]
        x.update(type='open', pts=d, sol='\n'.join(k[:4]))
        if d == 4: x.update(w=[60, 90], lvl=3)
    elif d[0] == 'a': x.update(type='abcd', a=d[1], opts=d[2], sol=r[7])
    elif d[0] == 'in': x.update(type='in', a=d[1], sol=r[7])
    else: x.update(type='tf', st=[[a, bool(b)] for a, b in d], sol=r[7])
    q.append(x)
for y, n, t, teza, a1, a2, c in W:
    q.append({'id': f'plw{y}-{n}', 'nr': f'temat {n}', 'src': f'Polski {y}', 'url': url(y), 'lvl': 3, 'topic': 'Wypracowanie', 'type': 'open', 'pts': 35, 'w': [300, 0], 'q': t + '\nNapisz plan albo całe wypracowanie. Odwołaj się do lektury obowiązkowej, innego utworu literackiego i kontekstów.', 'sol': PLAN.format(teza, a1, a2, c)})
def drill(i, src, n, topic, f, lvl, **k):
    qs, *op, sol = f; assert len(op) == 4, f
    sh = sum(map(ord, qs)) % 4; op2 = op[1:]; op2.insert(sh, op[0])
    q.append({'id': i, 'nr': str(n), 'src': src, 'url': '', 'lvl': lvl, 'topic': topic, 'type': 'abcd', 'bus': 1, 'dr': 1, 'q': qs, 'opts': op2, 'a': sh, 'sol': sol, **k})
books, cur = [], None
for n in (1, 2, 3):
    for l in open(f'{H}/lektury_{n}.txt'):
        l = l.rstrip('\n')
        if not l: continue
        if l[0] == '@':
            i, t, au, ep, ga, dt = l[1:].split('|'); cur = {'id': i, 't': t, 'au': au, 'ep': ep, 'ga': ga, 'dt': dt, 'P': [], 'H': [], 'M': [], 'K': []}; books.append(cur); c = 0
        elif l[0] == '?': c += 1; drill(f'plq-{cur["id"]}-{c}', cur['t'], c, 'Pytania do lektur', l[1:].split('|'), 1, bk=cur['id'])
        elif l[:2] in ('S:', 'C:'): cur[l[0]] = l[3:]
        else: cur[l[0]].append(l[3:]); assert l[1] == ':', l
cnt = {}
for l in KR.split('\n'):
    t, *f = l.split('|'); cnt[t] = cnt.get(t, 0) + 1
    drill(f'plk-{t[0].lower().replace("ś","s")}{"j" if t[0]=="J" else ""}-{cnt[t]}', 'Krótkie pytania', cnt[t], t, f, 2)
assert len({x['id'] for x in q}) == len(q)
for x in q:
    for p in x.get('p', '').split('+'): assert not p or p in txt, x['id']
    if 'bk' in x: assert any(b['id'] == x['bk'] for b in books), x
json.dump({'q': q, 'txt': txt, 'ksiazki': books, 'nauka': [{'id': a, 't': b, 'i': c} for a, b, c in NAUKA]}, open(H + '/../polski.json', 'w'), ensure_ascii=False)
print(len(q), 'zadań,', len(books), 'lektur,', len(txt), 'tekstów')
