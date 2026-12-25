from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Sequence

from trend_analyzer.models import TrendPost


@dataclass(frozen=True)
class RankedPost:
    post: TrendPost
    score: float


def rank_posts(
    posts: Sequence[TrendPost], now: datetime | None = None
) -> list[RankedPost]:
    if not posts:
        return []

    current_time = now or datetime.now(timezone.utc)
    if current_time.tzinfo is None:
        current_time = current_time.replace(tzinfo=timezone.utc)
    current_time = current_time.astimezone(timezone.utc)
    max_activity_signal = max(math.log1p(post.activity_signal) for post in posts) or 1.0
    max_interaction_signal = max(
        math.log1p(post.interactions) for post in posts
    ) or 1.0

    ranked: list[RankedPost] = []
    for post in posts:
        activity = math.log1p(post.activity_signal) / max_activity_signal
        if post.engagement_rate is None:
            engagement = math.log1p(post.interactions) / max_interaction_signal
        else:
            engagement = min(post.engagement_rate / 0.10, 1.0)
        age_hours = max(
            0.0, (current_time - post.published_at).total_seconds() / 3600
        )
        recency = math.exp(-age_hours / 72)
        score = 100 * (0.50 * activity + 0.30 * engagement + 0.20 * recency)
        ranked.append(RankedPost(post=post, score=score))

    return sorted(ranked, key=lambda item: (-item.score, item.post.post_id))
