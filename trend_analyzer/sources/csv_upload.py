from __future__ import annotations

import csv
from io import StringIO

from trend_analyzer.models import TrendPost

REQUIRED_COLUMNS = {
    "post_id",
    "platform",
    "media_type",
    "author",
    "text",
    "published_at",
    "views",
    "views_24h",
    "likes",
    "comments",
    "shares",
}


def load_posts_csv(contents: str) -> list[TrendPost]:
    reader = csv.DictReader(StringIO(contents))
    columns = set(reader.fieldnames or [])
    missing_columns = sorted(REQUIRED_COLUMNS - columns)
    if missing_columns:
        raise ValueError(f"Colunas obrigatórias ausentes: {', '.join(missing_columns)}")

    posts: list[TrendPost] = []
    for line_number, row in enumerate(reader, start=2):
        try:
            posts.append(TrendPost.from_mapping(row))
        except ValueError as error:
            raise ValueError(f"Linha {line_number}: {error}") from error

    if not posts:
        raise ValueError("O arquivo não contém publicações.")
    return posts
