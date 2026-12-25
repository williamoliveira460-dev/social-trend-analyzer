from __future__ import annotations

import os

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from trend_analyzer.scoring import rank_posts
from trend_analyzer.sources.csv_upload import load_posts_csv
from trend_analyzer.sources.demo import DemoSource
from trend_analyzer.sources.http import SourceError
from trend_analyzer.sources.reddit import RedditSource
from trend_analyzer.sources.youtube import YouTubeSource


st.set_page_config(page_title="Social Trend Analyzer", page_icon="📈", layout="wide")
st.title("Social Trend Analyzer")
st.caption(
    "Explore tendências públicas via APIs oficiais, CSV ou dados demonstrativos. "
    "O painel apenas lê dados: não publica nem interage nas redes."
)

def configured_secret(name: str) -> str | None:
    value = os.getenv(name)
    if value:
        return value
    try:
        value = st.secrets.get(name)
    except StreamlitSecretNotFoundError:
        return None
    return str(value) if value else None


data_mode = st.sidebar.radio(
    "Fonte de dados",
    ["Demonstração", "APIs oficiais", "Carregar CSV"],
)

if data_mode == "Demonstração":
    posts = DemoSource().fetch_posts()
    st.sidebar.info("Exibindo dados fictícios de demonstração.")
elif data_mode == "Carregar CSV":
    uploaded_file = st.sidebar.file_uploader("Arquivo CSV", type=["csv"])
    if uploaded_file is None:
        st.info("Carregue um CSV para analisar as publicações.")
        st.stop()
    try:
        posts = load_posts_csv(uploaded_file.getvalue().decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError) as error:
        st.error(f"Não foi possível carregar o CSV: {error}")
        st.stop()
else:
    youtube_key = configured_secret("YOUTUBE_API_KEY")
    reddit_id = configured_secret("REDDIT_CLIENT_ID")
    reddit_secret = configured_secret("REDDIT_CLIENT_SECRET")
    reddit_user_agent = configured_secret("REDDIT_USER_AGENT")
    youtube_query = st.sidebar.text_input("Busca no YouTube", value="viral")
    region_code = st.sidebar.text_input("Região do YouTube", value="BR", max_chars=2)
    subreddit_input = st.sidebar.text_input(
        "Subreddits (separados por vírgula)", value="popular, videos"
    )
    has_youtube = bool(youtube_key)
    has_reddit = bool(reddit_id and reddit_secret and reddit_user_agent)
    st.sidebar.caption(
        "Credenciais encontradas: "
        f"YouTube {'sim' if has_youtube else 'não'} · "
        f"Reddit {'sim' if has_reddit else 'não'}"
    )
    st.sidebar.caption("Configure-as em Streamlit Secrets; veja o README.")

    if st.sidebar.button(
        "Buscar tendências agora", disabled=not (has_youtube or has_reddit)
    ):
        fetched_posts = []
        errors = []
        if has_youtube:
            try:
                fetched_posts.extend(
                    YouTubeSource(
                        youtube_key,
                        query=youtube_query,
                        region_code=region_code,
                    ).fetch_posts()
                )
            except (SourceError, ValueError) as error:
                errors.append(f"YouTube: {error}")
        else:
            errors.append("YouTube ignorado: configure YOUTUBE_API_KEY.")

        if has_reddit:
            subreddits = tuple(
                name.strip()
                for name in subreddit_input.split(",")
                if name.strip()
            )
            try:
                fetched_posts.extend(
                    RedditSource(
                        reddit_id,
                        reddit_secret,
                        reddit_user_agent,
                        subreddits=subreddits,
                    ).fetch_posts()
                )
            except (SourceError, ValueError) as error:
                errors.append(f"Reddit: {error}")
        else:
            errors.append(
                "Reddit ignorado: configure REDDIT_CLIENT_ID, "
                "REDDIT_CLIENT_SECRET e REDDIT_USER_AGENT."
            )
        st.session_state["api_posts"] = fetched_posts
        st.session_state["api_errors"] = errors

    for error in st.session_state.get("api_errors", []):
        st.warning(error)
    posts = st.session_state.get("api_posts", [])
    if not posts:
        if st.session_state.get("api_errors"):
            st.info("Nenhuma fonte retornou publicações. Confira os avisos acima.")
        else:
            st.info(
                "Configure ao menos uma API e clique em “Buscar tendências agora”. "
                "As chaves não são necessárias para usar demonstração ou CSV."
            )
        st.stop()

ranked_posts = rank_posts(posts)
platforms = sorted({item.post.platform for item in ranked_posts})
selected_platforms = st.sidebar.multiselect(
    "Redes/fontes", platforms, default=platforms
)
query = st.sidebar.text_input("Buscar no texto, autor ou tipo").strip().casefold()

visible_posts = [
    item
    for item in ranked_posts
    if item.post.platform in selected_platforms
    and query
    in f"{item.post.text} {item.post.author} {item.post.media_type}".casefold()
]

if not visible_posts:
    st.info("Nenhuma publicação corresponde aos filtros.")
    st.stop()

top = visible_posts[0]
first, second, third = st.columns(3)
first.metric("Publicações no ranking", len(visible_posts))
second.metric("Maior pontuação", f"{top.score:.0f}/100")
third.metric("Fonte líder", top.post.platform)

st.subheader("Tendências em destaque")
for item in visible_posts:
    post = item.post
    with st.container(border=True):
        title_col, score_col = st.columns([5, 1])
        title_col.markdown(f"**{post.text}**")
        score_col.metric("Sinal", f"{item.score:.0f}/100")

        details = (
            f"{post.platform} · {post.media_type} · @{post.author} · "
            f"{post.published_at:%d/%m/%Y %H:%M UTC}"
        )
        st.caption(details)

        metric_cols = st.columns(4)
        metric_cols[0].metric(
            post.source_metric_label,
            f"{post.source_metric_value or post.views:,}",
        )
        if post.views > 0:
            metric_cols[1].metric(
                "Ritmo diário estimado"
                if post.platform == "YouTube"
                else "Visualizações / 24h",
                f"{post.views_24h:,}",
            )
        else:
            metric_cols[1].metric("Comentários", f"{post.comments:,}")
        metric_cols[2].metric("Interações", f"{post.interactions:,}")
        engagement_label = (
            f"{post.engagement_rate:.1%}"
            if post.engagement_rate is not None
            else "Sem dados de alcance"
        )
        metric_cols[3].metric("Taxa de interação", engagement_label)

        st.progress(item.score / 100, text="Sinal heurístico de tendência")
        if post.url:
            st.link_button("Abrir publicação", post.url)
