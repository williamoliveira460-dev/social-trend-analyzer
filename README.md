# Social Trend Analyzer

Painel demonstrativo para explorar tendências de vídeos e publicações em diferentes redes. A primeira versão aceita dados de demonstração ou um CSV fornecido por você; não coleta nem publica conteúdo em redes sociais.

## Executar localmente

Requer Python 3.10 ou superior.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Dados

O painel aceita CSV com estas colunas:

| Coluna | Descrição |
| --- | --- |
| `post_id` | Identificador da publicação |
| `platform` | Nome da rede ou fonte |
| `media_type` | Tipo, por exemplo `video` ou `post` |
| `author` | Autor ou conta |
| `text` | Legenda ou descrição |
| `published_at` | Data ISO 8601, preferencialmente com fuso horário |
| `url` | Link público da publicação (pode ficar vazio) |
| `views` | Visualizações acumuladas |
| `views_24h` | Visualizações nas últimas 24 horas |
| `likes`, `comments`, `shares` | Contagens de interações |

A pontuação é uma heurística para ordenar itens **dentro do conjunto carregado**, não uma previsão de viralidade: 50% sinal de visualizações nas últimas 24h (normalizado pelo maior valor do conjunto), 30% taxa de interação limitada a 10% e 20% recência, com decaimento exponencial de 72 horas. A fórmula é visível em `trend_analyzer/scoring.py`.

Os dados incluídos são fictícios e servem apenas para demonstrar o painel. Para integrar fontes reais, implemente um adaptador seguindo `TrendSource` em `trend_analyzer/sources/base.py`; use APIs oficiais ou dados para os quais você tenha autorização e respeite os termos e limites de cada plataforma.

## Testes

```bash
python -m unittest discover -s tests
```
