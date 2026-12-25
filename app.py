from __future__ import annotations

import streamlit as st

from trend_analyzer.scoring import rank_posts
from trend_analyzer.sources.csv_upload import load_posts_csv
from trend_analyzer.sources.demo import DemoSource


st.set_page_config(page_title="Social Trend Analyzer", page_icon="📈", layout="wide")
st.title("Social Trend Analyzer")
st.caption(
    "Explore sinais de tendência em dados demonstrativos ou em um CSV. "
    "Esta versão não busca nem publica conteúdo nas redes."
)

uploaded_file = st.sidebar.file_uploader("Carregar dados CSV", type=["csv"])
if uploaded_file:
    try:
        posts = load_posts_csv(uploaded_file.getvalue().decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError) as error:
        st.error(f"Não foi possível carregar o CSV: {error}")
        st.stop()
else:
    posts = DemoSource().fetch_posts()
    st.sidebar.info("Exibindo dados fictícios de demonstração.")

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
        metric_cols[0].metric("Visualizações", f"{post.views:,}")
        metric_cols[1].metric("Visualizações / 24h", f"{post.views_24h:,}")
        metric_cols[2].metric("Interações", f"{post.interactions:,}")
        metric_cols[3].metric("Taxa de interação", f"{post.engagement_rate:.1%}")

        st.progress(item.score / 100, text="Pontuação heurística de tendência")
        if post.url:
            st.link_button("Abrir publicação", post.url)
