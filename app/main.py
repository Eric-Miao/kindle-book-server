import os
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

ROOT_DIR = Path(__file__).resolve().parent.parent
BOOKS_DIR = ROOT_DIR / "books"
FRONTEND_DIR = ROOT_DIR / "frontend"
BOOKS_DIR.mkdir(exist_ok=True)
MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "1024"))
MAX_UPLOAD_SIZE = MAX_UPLOAD_SIZE_MB * 1024 * 1024

app = FastAPI(
    title="Kindle 图书服务",
    description="家庭内网使用的图书上传与下载 API",
    version="0.1.0",
)


def safe_book_path(filename: str) -> Path:
    """Return a path inside BOOKS_DIR and reject unsafe file names."""
    if not filename or filename in {".", ".."} or Path(filename).name != filename:
        raise HTTPException(status_code=400, detail="无效的文件名")
    return BOOKS_DIR / filename


@app.get("/api/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/books", tags=["books"])
def list_books() -> list[dict[str, int | str]]:
    return [
        {"name": path.name, "size": path.stat().st_size}
        for path in sorted(BOOKS_DIR.iterdir(), key=lambda item: item.name.lower())
        if path.is_file() and not path.name.startswith(".")
    ]


@app.post("/api/books", status_code=201, tags=["books"])
async def upload_book(file: UploadFile = File(...)) -> dict[str, int | str]:
    destination = safe_book_path(file.filename or "")
    temporary = destination.with_name(f".{destination.name}.uploading")
    size = 0
    try:
        with temporary.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_UPLOAD_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail=f"文件不能超过 {MAX_UPLOAD_SIZE_MB} MB",
                    )
                output.write(chunk)
        temporary.replace(destination)
    except HTTPException:
        temporary.unlink(missing_ok=True)
        raise
    except OSError as exc:
        temporary.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail="文件保存失败") from exc
    finally:
        await file.close()
    return {"name": destination.name, "size": destination.stat().st_size}


@app.get("/api/books/{filename}", tags=["books"])
def download_book(filename: str) -> FileResponse:
    book = safe_book_path(filename)
    if not book.is_file():
        raise HTTPException(status_code=404, detail="文件不存在")
    return FileResponse(book, filename=book.name, media_type="application/octet-stream")


app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
