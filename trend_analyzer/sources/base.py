from typing import Protocol, Sequence

from trend_analyzer.models import TrendPost


class TrendSource(Protocol):
    def fetch_posts(self) -> Sequence[TrendPost]:
        """Return normalized posts from one authorized data source."""
