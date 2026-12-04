"""Step 4: FastAPI layer. Run with:  uvicorn app.main:app --reload"""
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse

from app.batch import compare_batch
from app.functions import compare_functions
from app.similarity import template_ngrams

MAX_FILES = 200
MAX_BYTES = 1_000_000  # 1 MB per file

app = FastAPI(
    title="Code Plagiarism Checker",
    description="Flags structurally similar Python submissions using AST parsing.",
)


STATIC_DIR = Path(__file__).parent / "static"


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


def _unique_name(name: str, taken: set) -> str:
    """Two students may upload 'main.py'; keep both by adding a suffix."""
    if name not in taken:
        return name
    stem, dot, ext = name.rpartition(".")
    if not dot:
        stem, ext = name, ""
    i = 2
    while True:
        candidate = f"{stem}_{i}.{ext}" if ext else f"{stem}_{i}"
        if candidate not in taken:
            return candidate
        i += 1


# Plain `def` (not `async def`): FastAPI runs it in a worker thread, so the
# CPU-heavy comparison doesn't block the event loop.
@app.post("/compare")
def compare(
    files: List[UploadFile] = File(..., description="Python source files to compare"),
    template: Optional[UploadFile] = File(None, description="Optional starter code; shared boilerplate is ignored"),
    threshold: float = Query(0.8, ge=0.0, le=1.0, description="Flag whole-file pairs at or above this score"),
    function_threshold: float = Query(0.9, ge=0.0, le=1.0, description="Flag similar functions at or above this score"),
) -> dict:
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="Upload at least 2 files to compare.")
    if len(files) > MAX_FILES:
        raise HTTPException(status_code=400, detail=f"Too many files (max {MAX_FILES}).")

    exclude = None
    if template is not None and template.filename:
        try:
            exclude = template_ngrams(template.file.read(MAX_BYTES).decode("utf-8"))
        except (UnicodeDecodeError, SyntaxError, ValueError) as e:
            raise HTTPException(status_code=400, detail=f"Could not read template: {e}")

    submissions: Dict[str, str] = {}
    upload_errors: Dict[str, str] = {}
    taken: set = set()

    for f in files:
        name = _unique_name(f.filename or "unnamed.py", taken)
        taken.add(name)

        raw = f.file.read(MAX_BYTES + 1)  # read at most 1 byte over the limit
        if len(raw) > MAX_BYTES:
            upload_errors[name] = f"File too large (max {MAX_BYTES} bytes)."
            continue
        try:
            submissions[name] = raw.decode("utf-8")
        except UnicodeDecodeError:
            upload_errors[name] = "Not valid UTF-8 text."

    result = compare_batch(submissions, threshold=threshold, exclude=exclude)
    result["errors"].update(upload_errors)
    result["function_matches"] = compare_functions(submissions, threshold=function_threshold, exclude=exclude)
    return result