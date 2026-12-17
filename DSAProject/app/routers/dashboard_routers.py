from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from app.templates import templates
from app import data_state

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def root():
    return RedirectResponse("/overview", status_code=302)


@router.get("/overview", response_class=HTMLResponse)
def overview(request: Request):
    df = data_state.flights_df

    metrics = {
        "total_flights": 0,
        "avg_delay": 0.0,
        "top_hub": "—",
        "active_alerts": 0,
    }
    labels = []
    values = []

    if df is not None and len(df) > 0:
        metrics["total_flights"] = len(df)
        metrics["avg_delay"] = round(float(df["departure_delay_min"].mean()), 1)
        metrics["active_alerts"] = int((df["departure_delay_min"] > 120).sum())

        if data_state.top_airports:
            metrics["top_hub"] = data_state.top_airports[0][0]

        if "day_of_week" in df.columns:
            grouped = (
                df.groupby("day_of_week")["departure_delay_min"]
                .mean()
                .dropna()
            )
            labels = [str(x) for x in grouped.index.tolist()]
            values = [round(float(x), 2) for x in grouped.values.tolist()]

    return templates.TemplateResponse(
        request=request,
        name="overview.html",
        context={
            "metrics": metrics,
            "labels": labels,
            "values": values,
        },
    )