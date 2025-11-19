from datetime import datetime, timedelta

from app import db, Author, Category, Article, app


def seed():
    with app.app_context():
        if Author.query.count() > 0:
            print("Seed data already present.")
            return

        authors = [
            Author(name="Alex Morgan", bio="Award-winning journalist covering world news."),
            Author(name="Jamie Chen", bio="Technology reporter focusing on AI and data."),
        ]
        categories = [
            Category(name="World", description="International and geopolitical news."),
            Category(name="Technology", description="The latest in tech and innovation."),
        ]

        db.session.add_all(authors + categories)
        db.session.flush()

        articles = [
            Article(
                title="Global Leaders Convene for Climate Summit",
                summary="Nations outline new commitments to reduce emissions.",
                content="Leaders from over 100 countries gathered today to discuss actionable steps toward carbon neutrality...",
                published_at=datetime.utcnow() - timedelta(hours=3),
                author_id=authors[0].id,
                category_id=categories[0].id,
            ),
            Article(
                title="AI Advances Accelerate Medical Breakthroughs",
                summary="Healthcare companies report faster diagnostics with new AI models.",
                content="Research hospitals are deploying AI-assisted diagnostic tools that dramatically improve detection rates...",
                published_at=datetime.utcnow() - timedelta(days=1, hours=5),
                author_id=authors[1].id,
                category_id=categories[1].id,
            ),
        ]

        db.session.add_all(articles)
        db.session.commit()
        print("Seed data inserted.")


if __name__ == "__main__":
    seed()
