from datetime import datetime, timedelta, timezone

from trend_analyzer.models import TrendPost
from trend_analyzer.sources.base import TrendSource

_EXAMPLES = (
    ("demo-01", "Fonte A", "video", "criador_azul", "Receita rápida com 3 ingredientes", 2, 84000, 18500, 12000, 640, 920),
    ("demo-02", "Fonte B", "post", "ideias_em_casa", "Antes e depois de um espaço pequeno", 5, 46000, 9600, 6200, 310, 470),
    ("demo-03", "Fonte C", "video", "som_do_dia", "Desafio de ritmo para iniciantes", 9, 125000, 11200, 8200, 750, 1300),
    ("demo-04", "Fonte A", "post", "caderno_visual", "Paleta de cores da semana", 15, 22000, 1400, 1350, 82, 95),
    ("demo-05", "Fonte B", "video", "trilha_curta", "Um passeio de 30 segundos pela serra", 20, 98000, 6800, 5400, 220, 810),
    ("demo-06", "Fonte C", "post", "curiosidades_agora", "Você sabia? Um fato sobre o oceano", 28, 18000, 7200, 900, 110, 340),
    ("demo-07", "Fonte A", "video", "cozinha_minuto", "Ideia de almoço para dias corridos", 36, 155000, 7600, 5900, 410, 560),
    ("demo-08", "Fonte B", "post", "livros_e_cafe", "Três leituras para o fim de semana", 48, 12000, 2100, 1450, 95, 140),
    ("demo-09", "Fonte C", "video", "movimento_leve", "Alongamento simples para fazer em casa", 60, 73000, 3400, 2700, 130, 380),
    ("demo-10", "Fonte A", "post", "planeta_verde", "Pequenas mudanças para reduzir desperdício", 72, 31000, 1800, 2200, 180, 520),
)


class DemoSource(TrendSource):
    def fetch_posts(self) -> list[TrendPost]:
        now = datetime.now(timezone.utc)
        posts = []
        for (
            post_id,
            platform,
            media_type,
            author,
            text,
            hours_ago,
            views,
            views_24h,
            likes,
            comments,
            shares,
        ) in _EXAMPLES:
            posts.append(
                TrendPost(
                    post_id=post_id,
                    platform=platform,
                    media_type=media_type,
                    author=author,
                    text=text,
                    published_at=now - timedelta(hours=hours_ago),
                    url="",
                    views=views,
                    views_24h=views_24h,
                    likes=likes,
                    comments=comments,
                    shares=shares,
                )
            )
        return posts
