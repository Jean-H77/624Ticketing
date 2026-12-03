from pathlib import Path

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from api.v1.router import api_router
from core.demo import DEMO_ADMIN_EMAIL, DEMO_EMAIL, DEMO_PASSWORD
from seed import seed_database

seed_database(reset=True)

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(
    title="624Ticketing API",
    version="1.0.0",
    description=(
        "Event ticketing demo with PostgreSQL, MongoDB, and Redis.\n\n"
        f"**Customer login:** `{DEMO_EMAIL}` / `{DEMO_PASSWORD}`\n\n"
        f"**Admin login:** `{DEMO_ADMIN_EMAIL}` / `{DEMO_PASSWORD}`\n\n"
        "1. Open **Authentication → POST /login** and Execute (example is prefilled).\n"
        "2. The session cookie is set in your browser — protected routes work next.\n"
        "3. Cross-DB event detail: **GET /api/v1/events/{id}** "
        "(Postgres + Mongo + Redis cache/trending).\n"
        "4. Admin tools: **Admin** tag (`/api/v1/admin/...`) or the `/demo` panel.\n"
        "5. Performance experiment: **POST /api/v1/performance/cache-experiment** "
        "or the demo page at `/demo`."
    ),
    swagger_ui_parameters={
        "tryItOutEnabled": True,
        "persistAuthorization": True,
        "displayRequestDuration": True,
        "docExpansion": "list",
        "filter": True,
        "defaultModelsExpandDepth": -1,
    },
)

app.include_router(
    api_router,
    prefix="/api/v1",
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse(url="/docs")


@app.get("/demo", include_in_schema=False)
def demo_page():
    return FileResponse(STATIC_DIR / "index.html")


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    schema.setdefault("components", {}).setdefault("securitySchemes", {})
    schema["components"]["securitySchemes"]["SessionCookie"] = {
        "type": "apiKey",
        "in": "cookie",
        "name": "session_id",
        "description": (
            "Set automatically by POST /api/v1/auth/login. "
            "You usually do not need to paste a value here."
        ),
    }
    app.openapi_schema = schema
    return app.openapi_schema


app.openapi = custom_openapi
