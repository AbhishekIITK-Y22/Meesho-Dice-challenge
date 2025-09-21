from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

app = FastAPI(title="Smart COD Prototype APIs")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class RiskScoreRequest(BaseModel):
    user_id: str
    device_id: Optional[str] = None
    freeform_address: Optional[str] = None
    pin_code: Optional[str] = None
    cart_value: float
    category_ids: List[str] = []


class RiskScoreResponse(BaseModel):
    score_0_1: float
    tier: str
    actions: List[str]


@app.post("/risk-score", response_model=RiskScoreResponse)
def risk_score(req: RiskScoreRequest):
    if not (req.pin_code or req.freeform_address):
        raise HTTPException(status_code=400, detail={
            "error": "INVALID_INPUT",
            "message": "Provide pin_code or freeform_address"
        })
    # simple mock model
    score = 0.2
    actions: List[str] = []
    if req.cart_value < 500:
        score += 0.2
    if not req.device_id:
        score += 0.2
    tier = "low"
    if score >= 0.6:
        tier = "high"
        actions = ["confirm_whatsapp", "require_pin_drop", "offer_upi_pod"]
    elif score >= 0.4:
        tier = "medium"
        actions = ["confirm_whatsapp", "offer_upi_pod"]
    return RiskScoreResponse(score_0_1=round(score, 2), tier=tier, actions=actions)


class PodInitRequest(BaseModel):
    order_id: str
    amount: float
    method_pref: Optional[str] = "upi"


@app.post("/pod/initiate")
def pod_initiate(req: PodInitRequest):
    return {
        "method": "upi",
        "qr_payload": f"upi://pay?pa=demo@upi&am={req.amount}&tr={req.order_id}",
        "expires_at": "2025-10-01T10:35:00Z"
    }


class AddressNormalizeRequest(BaseModel):
    freeform: str
    language_hint: Optional[str] = None


@app.post("/address/normalize")
def address_normalize(req: AddressNormalizeRequest):
    text = req.freeform.strip()
    # ultra-simple mock normalization
    normalized = text.replace("  ", " ")
    return {
        "normalized": normalized,
        "components": {
            "city": "Rewa" if "Rewa" in text else None,
            "pin": "486001" if "486001" in text else None
        },
        "plus_code": "7MQ5+X9",
        "geo_lat": 24.53,
        "geo_lng": 81.30,
        "confidence_0_1": 0.78,
        "transliterated": normalized
    }


# --- Simple in-memory metrics store for demo ---
METRICS_EVENTS: List[dict] = []


class MetricsEvent(BaseModel):
    type: str  # one of: whatsapp_confirm, risk_scored, pod_initiated, upi_pod_success, delivery_success, delivery_fail
    value: Optional[float] = None


@app.post("/metrics/event")
def metrics_event(ev: MetricsEvent):
    METRICS_EVENTS.append({"type": ev.type, "value": ev.value, "ts": datetime.utcnow().isoformat()})
    return {"ok": True, "count": len(METRICS_EVENTS)}


@app.get("/metrics/kpis")
def metrics_kpis():
    def count(t: str) -> int:
        return sum(1 for e in METRICS_EVENTS if e["type"] == t)

    pod_initiated = count("pod_initiated") or 1  # avoid div/0
    upi_success = count("upi_pod_success")
    delivered = count("delivery_success")
    failed = count("delivery_fail")
    total_attempted = delivered + failed or 1
    risk_scored = count("risk_scored") or 1
    wa_conf = count("whatsapp_confirm")

    return {
        "cod_rto_pilot": round((failed / total_attempted) * 100, 1),
        "first_attempt_success": round((delivered / total_attempted) * 100, 1),
        "upi_pod_conversion": round((upi_success / pod_initiated) * 100, 1),
        "whatsapp_confirm_ctr": round((wa_conf / risk_scored) * 100, 1),
        "events": len(METRICS_EVENTS),
    }


