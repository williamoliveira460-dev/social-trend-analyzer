from __future__ import annotations

from datetime import datetime, timedelta, timezone

from trend_analyzer.models import TrendPost
from trend_analyzer.sources.base import TrendSource
from trend_analyzer.sources.http import SourceError, request_json

API_ROOT = "https://www.googleapis.com/youtube/v3"


class YouTubeSource(TrendSource):
    def __init__(
        self,
        api_key: str,
        query: str = "viral",
        region_code: str = "BR",
        limit: int = 20,
    ) -> None:
        if not api_key.strip():
            raise ValueError("A chave da YouTube Data API é obrigatória.")
        if not query.strip():
            raise ValueError("Informe um termo de busca do YouTube.")
        self.api_key = api_key
        self.query = query.strip()
        self.region_code = region_code.strip().upper()
        self.limit = min(max(limit, 1), 50)

    def fetch_posts(self) -> list[TrendPost]:
        now = datetime.now(timezone.utc)
        search = request_json(
            f"{API_ROOT}/search",
            params={
                "part": "snippet",
                "type": "video",
                "order": "viewCount",
                "publishedAfter": (now - timedelta(days=7)).isoformat(),
                "maxResults": self.limit,
                "regionCode": self.region_code,
                "q": self.query,
                "key": self.api_key,
            },
        )
        items = search.get("items", [])
        if not isinstance(items, list):
            raise SourceError("A YouTube API retornou resultados em formato inválido.")
        video_ids = [
            item.get("id", {}).get("videoId")
            for item in items
            if isinstance(item, dict)
            and isinstance(item.get("id"), dict)
            and item.get("id", {}).get("videoId")
        ]
        if not video_ids:
            return []

        response = request_json(
            f"{API_ROOT}/videos",
            params={
                "part": "snippet,statistics",
                "id": ",".join(video_ids),
                "key": self.api_key,
            },
        )

        posts: list[TrendPost] = []
        video_items = response.get("items", [])
        if not isinstance(video_items, list):
            raise SourceError("A YouTube API retornou vídeos em formato inválido.")
        for item in video_items:
            if not isinstance(item, dict):
                raise SourceError("A YouTube API retornou um vídeo em formato inválido.")
            snippet = item.get("snippet", {})
            statistics = item.get("statistics", {})
            if not isinstance(snippet, dict) or not isinstance(statistics, dict):
                raise SourceError("A YouTube API retornou metadados inválidos.")
            try:
                published_at = datetime.fromisoformat(
                    snippet["publishedAt"].replace("Z", "+00:00")
                ).astimezone(timezone.utc)
                views = int(statistics.get("viewCount", 0))
                likes = int(statistics.get("likeCount", 0))
                comments = int(statistics.get("commentCount", 0))
                video_id = item["id"]
            except (KeyError, TypeError, ValueError) as error:
                raise SourceError(
                    "A YouTube API retornou um vídeo com dados inválidos."
                ) from error

            age_hours = max(
                1.0, (now - published_at).total_seconds() / 3600
            )
            estimated_daily_views = round(
                views * min(1.0, 24 / age_hours)
            )
            posts.append(
                TrendPost(
                    post_id=f"youtube:{video_id}",
                    platform="YouTube",
                    media_type="video",
                    author=snippet.get("channelTitle", "Canal desconhecido"),
                    text=snippet.get("title", "Vídeo sem título"),
                    published_at=published_at,
                    url=f"https://www.youtube.com/watch?v={video_id}",
                    views=views,
                    views_24h=estimated_daily_views,
                    likes=likes,
                    comments=comments,
                    shares=0,
                    source_metric_label="Visualizações",
                    source_metric_value=views,
                )
            )
        return posts
