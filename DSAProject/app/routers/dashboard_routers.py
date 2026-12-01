from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.responses import RedirectResponse

from app.templates import templates

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
def root(): return RedirectResponse("/overview")

@router.get("/overview", response_class=HTMLResponse)
def overview(request: Request):
    return templates.TemplateResponse(request=request, name="overview.html")