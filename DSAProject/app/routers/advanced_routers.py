from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse

from app import data_state
from app.templates import templates

router = APIRouter()


@router.get("/priority", response_class=HTMLResponse)
def priority_page(request: Request):
    df = data_state.flights_df
    top_5 = df.nlargest(5, "ticket_revenue_usd")[
        ["flight_id", "airline", "ticket_revenue_usd", "origin_airport", "destination_airport"]
    ].to_dict("records")

    return templates.TemplateResponse(
        request=request,
        name="priority.html",
        context={"flight_queue": top_5}
    )


@router.post("/similarity", response_class=HTMLResponse)
def similarity_action(request: Request, airline: str = Form()):
    target = airline.strip()
    target_key = next((k for k in data_state.lsh.profiles if k.lower() == target.lower()), None)
    if not target_key:
        return templates.TemplateResponse(
            request=request,
            name="similarity.html",
            context={"error": f"Авиакомпания '{target}' не найдена"}
        )

    candidates = data_state.lsh.find_candidates(target_key)
    results = []

    for cand in candidates:
        score = data_state.lsh.jaccard(target_key, cand)
        if score > 0:
            target_routes = data_state.lsh.profiles[target_key]
            cand_routes = data_state.lsh.profiles[cand]

            common = len(target_routes & cand_routes)
            target_only = len(target_routes - cand_routes)
            cand_only = len(cand_routes - target_routes)

            results.append({
                "name": cand,
                "score": score,
                "common_routes": common,
                "target_only": target_only,
                "cand_only": cand_only
            })

    results.sort(key=lambda x: x["score"], reverse=True)

    return templates.TemplateResponse(
        request=request,
        name="similarity.html",
        context={"similar": results[:5], "target_name": target_key}
    )


@router.get("/hubs", response_class=HTMLResponse)
def hubs_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="hubs.html",
        context={"top_airports": data_state.top_airports}
    )