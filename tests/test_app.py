from fastapi.testclient import TestClient

from app.main import BOOKS_DIR, app

client = TestClient(app)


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
