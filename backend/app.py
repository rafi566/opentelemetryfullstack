import os
import sys
from datetime import datetime

from flask import Flask, jsonify, request
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor

app = Flask(__name__)

database_url = os.getenv("DATABASE_URL", "sqlite:///news.db")
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)


_tracing_configured = False


def _should_skip_tracing() -> bool:
    if os.getenv("OTEL_SDK_DISABLED", "").lower() in {"1", "true", "yes"}:
        return True

    argv = sys.argv
    if argv and os.path.basename(argv[0]).endswith("flask"):
        if len(argv) < 2 or argv[1] != "run":
            return True

    return False


def configure_tracing():
    global _tracing_configured
    if _tracing_configured or _should_skip_tracing():
        return

    service_name = os.getenv("OTEL_SERVICE_NAME", "backend")
    resource = Resource.create({"service.name": service_name})

    tracer_provider = TracerProvider(resource=resource)
    span_exporter = OTLPSpanExporter(endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317"))
    span_processor = BatchSpanProcessor(span_exporter)
    tracer_provider.add_span_processor(span_processor)
    trace.set_tracer_provider(tracer_provider)

    FlaskInstrumentor().instrument_app(app)
    with app.app_context():
        SQLAlchemyInstrumentor().instrument(engine=db.engine)
    RequestsInstrumentor().instrument()

    _tracing_configured = True


class Author(db.Model):
    __tablename__ = "authors"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    bio = db.Column(db.Text, nullable=True)
    articles = db.relationship("Article", back_populates="author", lazy=True)


class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    articles = db.relationship("Article", back_populates="category", lazy=True)


class Article(db.Model):
    __tablename__ = "articles"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(256), nullable=False)
    summary = db.Column(db.String(512), nullable=True)
    content = db.Column(db.Text, nullable=False)
    published_at = db.Column(db.DateTime, default=datetime.utcnow)
    author_id = db.Column(db.Integer, db.ForeignKey("authors.id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)

    author = db.relationship("Author", back_populates="articles")
    category = db.relationship("Category", back_populates="articles")


@app.route("/health")
def health():
    return {"status": "ok"}


@app.route("/articles", methods=["GET"])
def list_articles():
    query = Article.query.order_by(Article.published_at.desc()).all()
    payload = [
        {
            "id": article.id,
            "title": article.title,
            "summary": article.summary,
            "published_at": article.published_at.isoformat(),
            "author": article.author.name,
            "category": article.category.name,
        }
        for article in query
    ]
    return jsonify(payload)


@app.route("/articles/<int:article_id>", methods=["GET"])
def get_article(article_id: int):
    article = Article.query.get_or_404(article_id)
    payload = {
        "id": article.id,
        "title": article.title,
        "summary": article.summary,
        "content": article.content,
        "published_at": article.published_at.isoformat(),
        "author": {
            "id": article.author.id,
            "name": article.author.name,
            "bio": article.author.bio,
        },
        "category": {
            "id": article.category.id,
            "name": article.category.name,
            "description": article.category.description,
        },
    }
    return jsonify(payload)


@app.route("/articles", methods=["POST"])
def create_article():
    data = request.json or {}
    required_fields = ["title", "content", "author_id", "category_id"]
    if not all(field in data for field in required_fields):
        return {"error": "Missing required fields"}, 400

    article = Article(
        title=data["title"],
        summary=data.get("summary"),
        content=data["content"],
        author_id=data["author_id"],
        category_id=data["category_id"],
        published_at=datetime.fromisoformat(data.get("published_at")) if data.get("published_at") else datetime.utcnow(),
    )

    db.session.add(article)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return {"error": "Invalid author or category"}, 400

    return {"id": article.id}, 201


if __name__ == "__main__":
    configure_tracing()
    app.run(host="0.0.0.0", port=5000)
else:
    configure_tracing()
