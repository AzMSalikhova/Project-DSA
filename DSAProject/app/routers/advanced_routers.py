from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse
from app import data_state
from app.templates import templates

router = APIRouter()


@router.get("/priority", response_class=HTMLResponse)
def priority_page(request: Request):
    top = data_state.flight_queue.peek_top(5)
    flights = []

    for revenue, fid in top:
        f = data_state.hash_map.get(fid) or {}
        flights.append({
            "flight_id": fid,
            "revenue": revenue,
            "airline": f.get("airline", ""),
            "origin": f.get("origin_airport", ""),
            "destination": f.get("destination_airport", ""),
        })

    return templates.TemplateResponse(
        request=request,
        name="priority.html",
        context={"flight_queue": flights},
    )


@router.get("/hubs", response_class=HTMLResponse)
def hubs_page(request: Request):
    top = data_state.top_airports[:5]
    max_score = top[0][1] if top else 1.0

    hubs = []
    for airport, score in top:
        hubs.append({
            "airport": airport,
            "score": score,
            "width": round((score / max_score) * 100, 1) if max_score else 0,
        })

    return templates.TemplateResponse(
        request=request,
        name="hubs.html",
        context={"top_airports": hubs},
    )

@router.get("/similarity", response_class=HTMLResponse)
def similarity_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="similarity.html",
    )


@router.post("/similarity", response_class=HTMLResponse)
def similarity_action(request: Request, airline: str = Form()):
    target = airline.strip()

    if data_state.lsh is None:
        return templates.TemplateResponse(
            request=request,
            name="similarity.html",
            context={"error": "LSH ещё не загружен"},
        )

    profiles = data_state.lsh.profiles
    target_key = next(
        (k for k in profiles if k.lower() == target.lower()),
        None,
    )

    if not target_key:
        return templates.TemplateResponse(
            request=request,
            name="similarity.html",
            context={"error": f"Авиакомпания '{target}' не найдена"},
        )

    candidates = data_state.lsh.find_candidates(target_key)
    results = []

    for cand in candidates:
        score = data_state.lsh.jaccard(target_key, cand)
        if score <= 0:
            continue

        target_dests = profiles[target_key]
        cand_dests = profiles[cand]

        results.append({
            "name": cand,
            "score": score,
            "common_routes": len(target_dests & cand_dests),
            "target_only": len(target_dests - cand_dests),
            "cand_only": len(cand_dests - target_dests),
        })

    results.sort(key=lambda x: x["score"], reverse=True)

    return templates.TemplateResponse(
        request=request,
        name="similarity.html",
        context={
            "similar": results[:5],
            "target_name": target_key,
        },
    )


@router.get("/anomalies", response_class=HTMLResponse)
def anomalies_page(request: Request):
    if data_state.isf is None:
        return templates.TemplateResponse(
            request=request,
            name="anomalies.html",
            context={"error": "Модель аномалий ещё не загружена"},
        )

    return templates.TemplateResponse(
        request=request,
        name="anomalies.html",
        context={"anomalies": data_state.isf.top_anomalies},
    )