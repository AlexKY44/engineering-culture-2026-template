"""HTTP-шар сервісу: чотири ендпойнти і нічого зайвого."""

import logging
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request, Response

from app import __version__
from app.config import settings
from app.metrics import get_metrics, record_request
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.observability import log_event
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

log_event(
    "service.start",
    app_name=settings.app_name,
    app_env=settings.app_env,
)

app.include_router(summary_router)
app.include_router(reports_router)


@app.middleware("http")
async def request_logging(request: Request, call_next):
    request_id = uuid4().hex
    start = perf_counter()

    try:
        response = await call_next(request)
    except Exception as exc:
        duration_ms = (perf_counter() - start) * 1000
        record_request(500, duration_ms)

        log_event(
            "request",
            logging.ERROR,
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status=500,
            duration_ms=round(duration_ms, 2),
            exception=type(exc).__name__,
        )
        raise

    duration_ms = (perf_counter() - start) * 1000
    status = response.status_code
    record_request(status, duration_ms)

    if status >= 500:
        level = logging.ERROR
    elif status >= 400:
        level = logging.WARNING
    else:
        level = logging.INFO

    log_event(
        "request",
        level,
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status=status,
        duration_ms=round(duration_ms, 2),
    )

    response.headers["X-Request-ID"] = request_id

    return response


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def metrics() -> dict[str, object]:
    return get_metrics()


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None,
    sort: str = "created_at",
    q: str | None = None,
) -> list[Item]:
    items = storage.list_all()

    if status is not None:
        items = [item for item in items if item.status == status]

    if q:
        query = q.casefold()
        items = [item for item in items if query in item.title.casefold()]

    newest_first = sort.startswith("-")
    field = sort.lstrip("-")

    if field != "created_at":
        raise HTTPException(
            status_code=422,
            detail="Сортувати можна лише за created_at",
        )

    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    log_event("item.created", item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(
            status_code=404,
            detail="Запис не знайдено",
        )
    return Response(status_code=204)


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    item = storage.update(item_id, payload)

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Запис не знайдено",
        )

    return item
