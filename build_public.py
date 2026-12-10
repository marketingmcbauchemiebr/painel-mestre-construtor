"""Gera a versão pública do Painel Mestre Construtor (site estático para GitHub Pages).

Uso: python3 build_public.py <pasta_api> <pasta_relatorios> <saida> <atualizado> <data_relatorios>
"""
import csv, json, os, sys

api, rel, out, atualizado, data_rel = sys.argv[1:6]

def load(path, nums):
    with open(path, newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in nums:
            r[k] = int(float(r[k])) if r.get(k) not in (None, '') else 0
    return rows

D = {
    'membros': load(f'{api}/membros_mensal.csv', ['novos', 'acumulado']),
    'lojas': load(f'{api}/lojas_membros_mes.csv', ['novos']),
    'campanha': load(f'{api}/campanha_respostas.csv', ['membros']),
    'prof': load(f'{api}/profissoes.csv', ['membros']),
    'capac': load(f'{rel}/capacitacao_mensal.csv', ['inscricoes', 'alunos', 'conclusoes']),
    'cursos': load(f'{rel}/cursos.csv', ['inscritos', 'alunos', 'concluidos', 'em_andamento']),
    'com': load(f'{rel}/comunicacao_mensal.csv', ['publicacoes', 'visualizacoes', 'visualizadores_unicos', 'reacoes',
                                                   'reagentes_unicos', 'comentarios', 'comentaristas_unicos']),
    'premios': load(f'{rel}/premios_mensal.csv', ['resgates', 'valor_resgatado']),
    'meta': {'atualizado': atualizado, 'relatorios': data_rel},
}

tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'public_template.html'), encoding='utf-8').read()
data = json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
html = tpl.replace('/*__DATA__*/null', data)

os.makedirs(out, exist_ok=True)
open(f'{out}/index.html', 'w', encoding='utf-8').write(html)
open(f'{out}/robots.txt', 'w').write(
    "# Painel interno da MC-Bauchemie: nao indexar nem usar para treinar IA\n"
    "User-agent: *\nDisallow: /\n\n"
    + ''.join(f"User-agent: {b}\nDisallow: /\n\n" for b in [
        'GPTBot', 'ChatGPT-User', 'OAI-SearchBot', 'ClaudeBot', 'Claude-Web', 'Claude-SearchBot', 'anthropic-ai',
        'Google-Extended', 'CCBot', 'PerplexityBot', 'Perplexity-User', 'Bytespider', 'Amazonbot', 'Applebot-Extended',
        'meta-externalagent', 'FacebookBot', 'cohere-ai', 'Diffbot', 'YouBot', 'Timpibot', 'ImagesiftBot', 'omgili']))
open(f'{out}/.nojekyll', 'w').write('')
print('ok', len(html), 'bytes')
