from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse

from app import data_state
from app.templates import templates

router = APIRouter()


@router.get("/delays", response_class=HTMLResponse)
def delays_page(request: Request):
    return templates.TemplateResponse(request=request, name="delays.html")


@router.post("/delays", response_class=HTMLResponse)
def delays_action(request: Request, from_id: str = Form(), to_id: str = Form()):
    from_row = data_state.hash_map.get(from_id.strip().upper())
    to_row = data_state.hash_map.get(to_id.strip().upper())

    if not from_row or not to_row:
        return templates.TemplateResponse(
            request=request,
            name="delays.html",
            context={"error": "Один из рейсов не найден"}
        )
    try:
        l_idx = int(from_row['row_index'])
        r_idx = int(to_row['row_index'])
        total = data_state.st.query(min(l_idx, r_idx), max(l_idx, r_idx))

        return templates.TemplateResponse(
            request=request,
            name="delays.html",
            context={"sum_result": total, "from_id": from_id, "to_id": to_id}
        )

    except Exception as e:
        return templates.TemplateResponse(
            request=request,
            name="delays.html",
            context={"error": f"Ошибка: {e}"}
        )


@router.get("/compensation", response_class=HTMLResponse)
def comp_page(request: Request):
    return templates.TemplateResponse(request=request, name="compensation.html")


@router.post("/compensation", response_class=HTMLResponse)
def comp_action(request: Request, k: int = Form()):
    threshold, affected_flights = data_state.bs.find_threshold_with_flights(k, data_state.flights_df)
    if threshold is not None:
        return templates.TemplateResponse(
            request=request,
            name="compensation.html",
            context={
                "threshold_result": threshold,
                "affected_flights": affected_flights
            }
        )
    return templates.TemplateResponse(
        request=request,
        name="compensation.html",
        context={"error": "Недостаточно рейсов"}
    )


@router.get("/stats", response_class=HTMLResponse)
def stats_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="stats.html",
        context={"bootstrap": data_state.bootstrap}
    )