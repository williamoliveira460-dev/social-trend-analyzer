# Social Trend Analyzer

Painel para explorar tendências de vídeos do YouTube e publicações do Reddit. A busca nas APIs é manual, acionada pelo botão **Buscar tendências agora**. O app só lê dados públicos: não publica, comenta nem interage nas redes. Demonstração e upload de CSV continuam disponíveis sem credenciais.

## Executar localmente

Requer Python 3.10 ou superior.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Publicar no Streamlit Community Cloud

1. Acesse [share.streamlit.io](https://share.streamlit.io/) e entre com a conta GitHub que tem acesso ao repositório.
2. Crie um app apontando para `williamoliveira460-dev/social-trend-analyzer`, branch `main` e arquivo principal `app.py`.
3. Implante o app. Sem credenciais, ele abre no modo de demonstração.
4. Para habilitar YouTube/Reddit, adicione as chaves na seção **Settings → Secrets** do app usando o formato mostrado abaixo; nunca as coloque no código ou em commits.

## Conectar as APIs

Ative a YouTube Data API v3 no Google Cloud e crie uma aplicação Reddit para obter as credenciais de leitura. Configure os valores localmente em `.streamlit/secrets.toml` (não versione esse arquivo) ou nos Secrets do serviço de hospedagem:

```toml
YOUTUBE_API_KEY = "sua-chave"
REDDIT_CLIENT_ID = "id-da-aplicacao"
REDDIT_CLIENT_SECRET = "segredo-da-aplicacao"
REDDIT_USER_AGENT = "social-trend-analyzer/0.1 by u/seu_usuario"
```

O painel informa quais credenciais estão configuradas e mostra erros retornados pelas APIs. A busca do YouTube usa o termo e a região escolhidos na interface e considera vídeos publicados nos últimos sete dias. O ritmo diário é uma estimativa baseada nas visualizações acumuladas e na idade do vídeo, pois a API não fornece histórico de visualizações por hora. O Reddit consulta os posts do dia nos subreddits informados; usa upvotes como sinal de atividade e não estima alcance ou taxa de interação quando a plataforma não fornece impressões.

As APIs podem aplicar limites de cota, autenticação e termos de uso próprios. Configure apenas credenciais suas; elas são lidas de variáveis/Secrets e não são gravadas no repositório. Esta versão não executa buscas agendadas: cada atualização é solicitada manualmente.

## Carregar CSV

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

A pontuação é uma heurística para ordenar itens **dentro do conjunto carregado**, não uma previsão de viralidade: 50% sinal de atividade normalizado pelo maior valor do conjunto (ritmo diário estimado no YouTube, upvotes no Reddit), 30% taxa de interação (ou volume relativo de interações quando não há dados de alcance) e 20% recência, com decaimento exponencial de 72 horas. A fórmula é visível em `trend_analyzer/scoring.py`.

Os dados incluídos são fictícios e servem apenas para demonstrar o painel. Os adaptadores oficiais ficam em `trend_analyzer/sources/`; novas fontes podem seguir o contrato `TrendSource` em `trend_analyzer/sources/base.py`.

## Testes

```bash
python -m unittest discover -s tests
```
