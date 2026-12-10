# Gerador do Painel Mestre Construtor

Ramo de trabalho (não publicado no Pages). A página publicada fica no ramo `main`.

- `build_api.py` — puxa membros ativos da API da plataforma e gera os CSVs de membros, lojas, campanha e profissões (`NOZ_KEY=... python3 build_api.py api`).
- `rel/` — totais mensais dos relatórios exportados (capacitação, cursos, comunicação, prêmios). `rel/DATA_RELATORIOS.txt` guarda a data da exportação.
- `build_public.py` + `public_template.html` — geram a página (`python3 build_public.py api rel site <data_api> <data_relatorios>`).

A chave da API nunca é salva neste repositório.
