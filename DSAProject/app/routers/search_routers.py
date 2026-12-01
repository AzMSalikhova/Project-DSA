from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse

from app.templates import templates
from app import data_state

router = APIRouter()

@router.get("/search", response_class=HTMLResponse)
def search_page(request: Request, error: str = None):
    return templates.TemplateResponse(
        request=request,
        name="search.html",
        context={"error": error}
    )

@router.post("/search", response_class=HTMLResponse)
def search_action(request: Request, flight_id: str = Form()):
    found = data_state.hash_map.get(flight_id.strip().upper())
    if found:
        return templates.TemplateResponse(
            request=request,
            name="search.html",
            context={"flight": found}
        )

    return templates.TemplateResponse(
        request=request,
        name="search.html",
        context={"error": "Рейс не найден"}
    )