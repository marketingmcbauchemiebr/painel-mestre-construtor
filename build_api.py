"""Puxa membros ativos da API Noz e gera os CSVs de membros, lojas, campanha e profissões.

Uso: NOZ_KEY=... python3 build_api.py <pasta_saida>
"""
import collections, csv, json, os, sys, urllib.request

K = os.environ['NOZ_KEY']
B = 'https://api.nozcomunidades.com.br/api/public/v1'
O = sys.argv[1].rstrip('/') + '/'
os.makedirs(O, exist_ok=True)


def get(p):
    r = urllib.request.Request(B + p, headers={'Authorization': 'Bearer ' + K})
    return json.load(urllib.request.urlopen(r, timeout=60))


cf = {f['key']: f for f in get('/custom-fields')}
lojas = {o['value']: o['label'] for o in cf['qual_sua_loja']['options']}
profs = {o['value']: o['label'] for o in cf['profissao']['options']}

R, cur = [], None
while True:
    d = get('/members?status=active&limit=100' + ('&cursor=' + cur if cur else ''))
    for m in d['data']:
        c = m.get('customFields') or {}
        R.append((m['createdAt'][:7], c.get('qual_sua_loja'), c.get('profissao')))
    cur = d.get('nextCursor')
    if not cur:
        break
print('ativos', len(R))


def writer(name, header):
    f = open(O + name, 'w', newline='', encoding='utf-8')
    w = csv.writer(f)
    w.writerow(header)
    return f, w


# membros por mês (a partir de 2024)
mc = collections.Counter(r[0] for r in R)
acc = 0
f, w = writer('membros_mensal.csv', ['mes', 'novos', 'acumulado'])
for m in sorted(mc):
    acc += mc[m]
    if m >= '2024-03':
        w.writerow([m, mc[m], acc])
f.close()


# lojas: todas as opções oficiais, exceto 'o' e 'outra'
def rede(lbl):
    return lbl.split(' - ')[0].replace(' ProCenter', '').replace(' Store', '').strip()


lm = collections.Counter()
for mes, l, _ in R:
    if l and l not in ('o', 'outra'):
        lm[(l, mes if mes >= '2026-08' else 'antes')] += 1
f, w = writer('lojas_membros_mes.csv', ['loja', 'rede', 'mes', 'novos'])
for k, lbl in sorted(lojas.items(), key=lambda x: x[1]):
    if k in ('o', 'outra'):
        continue
    rows = [(m, n) for (kk, m), n in lm.items() if kk == k] or [('antes', 0)]
    for m, n in sorted(rows):
        w.writerow([lbl, rede(lbl), m, n])
f.close()


# campanha (desde ago/26)
def cat(l):
    if not l:
        return 'Sem resposta'
    if l == 'outra':
        return 'Outra loja'
    if l == 'o':
        return 'Não identificado (código "o")'
    return 'Loja parceira'


cc = collections.Counter((mes, cat(l)) for mes, l, _ in R if mes >= '2026-08')
f, w = writer('campanha_respostas.csv', ['mes', 'resposta', 'membros'])
for (m, c), n in sorted(cc.items()):
    w.writerow([m, c, n])
f.close()

# profissões
pc = collections.Counter((profs.get(p, 'Outros') if p else 'Não informado') for _, _, p in R)
top = [k for k, _ in pc.most_common() if k not in ('Outros', 'Não informado')][:11]
agg = collections.Counter()
for k, n in pc.items():
    agg[k if k in top or k == 'Não informado' else 'Outros'] += n
f, w = writer('profissoes.csv', ['profissao', 'membros'])
for k, n in agg.most_common():
    w.writerow([k, n])
f.close()
