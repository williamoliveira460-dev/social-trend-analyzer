from datetime import datetime, timedelta, timezone
import unittest

from trend_analyzer.models import TrendPost
from trend_analyzer.scoring import rank_posts
from trend_analyzer.sources.csv_upload import load_posts_csv


def make_post(post_id: str, *, views_24h: int, likes: int, age_hours: int) -> TrendPost:
    return TrendPost(
        post_id=post_id,
        platform="Fonte de teste",
        media_type="video",
        author="autor",
        text="publicação de teste",
        published_at=datetime.now(timezone.utc) - timedelta(hours=age_hours),
        url="",
        views=1000,
        views_24h=views_24h,
        likes=likes,
        comments=0,
        shares=0,
    )


class TrendAnalyzerTests(unittest.TestCase):
    def test_ranking_prioritizes_growth_and_recent_engagement(self) -> None:
        posts = [
            make_post("old", views_24h=100, likes=10, age_hours=100),
            make_post("rising", views_24h=9000, likes=100, age_hours=2),
        ]

        ranked = rank_posts(posts)

        self.assertEqual(ranked[0].post.post_id, "rising")
        self.assertGreaterEqual(ranked[0].score, 0)
        self.assertLessEqual(ranked[0].score, 100)

    def test_empty_ranking_is_empty(self) -> None:
        self.assertEqual(rank_posts([]), [])

    def test_csv_loader_rejects_negative_counts(self) -> None:
        csv_text = (
            "post_id,platform,media_type,author,text,published_at,views,"
            "views_24h,likes,comments,shares\n"
            "x,Demo,video,ana,text,2026-12-25T10:00:00Z,100,-1,1,1,1\n"
        )

        with self.assertRaisesRegex(ValueError, "Linha 2"):
            load_posts_csv(csv_text)

    def test_csv_loader_reports_incomplete_rows(self) -> None:
        csv_text = (
            "post_id,platform,media_type,author,text,published_at,views,"
            "views_24h,likes,comments,shares\n"
            "x,Demo,video,ana\n"
        )

        with self.assertRaisesRegex(ValueError, "Linha 2"):
            load_posts_csv(csv_text)

    def test_csv_loader_accepts_valid_rows(self) -> None:
        csv_text = (
            "post_id,platform,media_type,author,text,published_at,url,views,"
            "views_24h,likes,comments,shares\n"
            "x,Demo,video,ana,text,2026-12-25T10:00:00Z,,100,20,10,2,1\n"
        )

        posts = load_posts_csv(csv_text)

        self.assertEqual(posts[0].interactions, 13)
        self.assertEqual(posts[0].published_at.tzinfo, timezone.utc)


if __name__ == "__main__":
    unittest.main()
