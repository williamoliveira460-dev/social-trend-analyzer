from __future__ import annotations

import base64
import re
from datetime import datetime, timezone

from trend_analyzer.models import TrendPost
from trend_analyzer.sources.base import TrendSource
from trend_analyzer.sources.http import SourceError, request_json

REDDIT_ROOT = "https://oauth.reddit.com"
REDDIT_TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
SUBREDDIT_PATTERN = re.compile(r"^[A-Za-z0-9_]+$")


class RedditSource(TrendSource):
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        user_agent: str,
        subreddits: tuple[str, ...] = ("popular", "videos"),
        limit: int = 20,
    ) -> None:
        if not client_id.strip() or not client_secret.strip() or not user_agent.strip():
            raise ValueError(
                "Client ID, client secret e User-Agent do Reddit são obrigatórios."
            )
        if not subreddits or any(
            not SUBREDDIT_PATTERN.fullmatch(name) for name in subreddits
        ):
            raise ValueError("Informe nomes válidos de subreddits, separados por vírgula.")
        self.client_id = client_id
        self.client_secret = client_secret
        self.user_agent = user_agent
        self.subreddits = tuple(dict.fromkeys(subreddits))[:5]
        self.limit = min(max(limit, 1), 100)

    def _access_token(self) -> str:
        credentials = base64.b64encode(
            f"{self.client_id}:{self.client_secret}".encode()
        ).decode()
        response = request_json(
            REDDIT_TOKEN_URL,
            method="POST",
            form={"grant_type": "client_credentials"},
            headers={
                "Authorization": f"Basic {credentials}",
                "User-Agent": self.user_agent,
            },
        )
        token = response.get("access_token")
        if not isinstance(token, str) or not token:
            raise ValueError("A resposta do Reddit não continha um token de acesso.")
        return token

    def fetch_posts(self) -> list[TrendPost]:
        token = self._access_token()
        posts: list[TrendPost] = []
        for subreddit in self.subreddits:
            response = request_json(
                f"{REDDIT_ROOT}/r/{subreddit}/top.json",
                params={"t": "day", "limit": self.limit, "raw_json": 1},
                headers={
                    "Authorization": f"Bearer {token}",
                    "User-Agent": self.user_agent,
                },
            )
            listing = response.get("data")
            if not isinstance(listing, dict):
                raise SourceError(
                    f"O Reddit retornou uma resposta inválida para r/{subreddit}."
                )
            children = listing.get("children", [])
            if not isinstance(children, list):
                raise SourceError(
                    f"O Reddit retornou posts em formato inválido para r/{subreddit}."
                )
            for child in children:
                if not isinstance(child, dict) or not isinstance(
                    child.get("data"), dict
                ):
                    raise SourceError(
                        f"O Reddit retornou um post em formato inválido para r/{subreddit}."
                    )
                data = child.get("data", {})
                try:
                    post_id = data["id"]
                    created_at = datetime.fromtimestamp(
                        float(data["created_utc"]), timezone.utc
                    )
                    score = max(0, int(data.get("score", 0)))
                    comments = max(0, int(data.get("num_comments", 0)))
                    title = data["title"]
                    author = data.get("author") or "[deleted]"
                except (KeyError, TypeError, ValueError, OverflowError):
                    raise SourceError(
                        f"O Reddit retornou um post incompleto em r/{subreddit}."
                    ) from None
                permalink = data.get("permalink", "")
                posts.append(
                    TrendPost(
                        post_id=f"reddit:{post_id}",
                        platform="Reddit",
                        media_type="video" if data.get("is_video") else "post",
                        author=author,
                        text=title,
                        published_at=created_at,
                        url=f"https://www.reddit.com{permalink}" if permalink else "",
                        views=0,
                        views_24h=0,
                        likes=score,
                        comments=comments,
                        shares=0,
                        source_metric_label="Upvotes",
                        source_metric_value=score,
                    )
                )
        return posts
