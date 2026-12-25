from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Mapping


@dataclass(frozen=True)
class TrendPost:
    post_id: str
    platform: str
    media_type: str
    author: str
    text: str
    published_at: datetime
    url: str
    views: int
    views_24h: int
    likes: int
    comments: int
    shares: int
    source_metric_label: str = "Visualizações"
    source_metric_value: int | None = None

    @property
    def interactions(self) -> int:
        return self.likes + self.comments + self.shares

    @property
    def engagement_rate(self) -> float | None:
        if self.views <= 0:
            return None
        return self.interactions / self.views

    @property
    def activity_signal(self) -> int:
        if self.views_24h > 0:
            return self.views_24h
        if self.source_metric_value is not None:
            return self.source_metric_value
        return self.views

    @classmethod
    def from_mapping(cls, row: Mapping[str, str | None]) -> TrendPost:
        required_text = ("post_id", "platform", "media_type", "author", "text")

        def text_value(field: str) -> str:
            value = row.get(field)
            return value.strip() if isinstance(value, str) else ""

        missing = [field for field in required_text if not text_value(field)]
        if missing:
            raise ValueError(f"Campos obrigatórios vazios: {', '.join(missing)}")

        try:
            published_raw = text_value("published_at")
            if not published_raw:
                raise ValueError("data ausente")
            published_at = datetime.fromisoformat(published_raw)
            if published_at.tzinfo is None:
                published_at = published_at.replace(tzinfo=timezone.utc)
            counts = {
                field: int(text_value(field))
                for field in ("views", "views_24h", "likes", "comments", "shares")
            }
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(
                "Data inválida ou contagem ausente/inválida; use data ISO 8601 "
                "e números inteiros não negativos."
            ) from error

        if any(value < 0 for value in counts.values()):
            raise ValueError("As contagens não podem ser negativas.")

        return cls(
            post_id=text_value("post_id"),
            platform=text_value("platform"),
            media_type=text_value("media_type"),
            author=text_value("author"),
            text=text_value("text"),
            published_at=published_at.astimezone(timezone.utc),
            url=text_value("url"),
            **counts,
        )
