from fastapi.testclient import TestClient

from app.main import BOOKS_DIR, app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_homepage_renders_books_without_javascript():
    name = "kindle test & book.epub"
    book = BOOKS_DIR / name
    book.write_bytes(b"book")
    try:
        response = client.get("/")
        assert response.status_code == 200
        assert "kindle test &amp; book.epub" in response.text
        assert 'href="/api/books/kindle%20test%20%26%20book.epub"' in response.text
        assert "正在读取" not in response.text
    finally:
        book.unlink(missing_ok=True)


def test_upload_list_and_download():
    name = "test-book.epub"
    content = b"example book"
    try:
        response = client.post("/api/books", files={"file": (name, content)})
        assert response.status_code == 201
        assert response.json() == {"name": name, "size": len(content)}

        response = client.get("/api/books")
        assert {"name": name, "size": len(content)} in response.json()

        response = client.get(f"/api/books/{name}")
        assert response.status_code == 200
        assert response.content == content
        assert 'filename="test-book.epub"' in response.headers["content-disposition"]
    finally:
        (BOOKS_DIR / name).unlink(missing_ok=True)


def test_rejects_unsafe_filename():
    response = client.post("/api/books", files={"file": ("../secret.txt", b"no")})
    assert response.status_code == 400


def test_missing_book_returns_404():
    assert client.get("/api/books/missing.epub").status_code == 404


def test_rejects_oversized_upload(monkeypatch):
    monkeypatch.setattr("app.main.MAX_UPLOAD_SIZE", 4)
    name = "too-large.epub"
    response = client.post("/api/books", files={"file": (name, b"12345")})
    assert response.status_code == 413
    assert not (BOOKS_DIR / name).exists()
    assert not (BOOKS_DIR / f".{name}.uploading").exists()
