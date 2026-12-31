"""ASHA Saathi PHC server: receives offline-synced data from ASHA phones and serves the
Medical Officer dashboard.  Run:  python -m uvicorn backend.main:app --port 8000

Env:
  DATABASE_URL / POSTGRES_URL  use Postgres (e.g. Neon on Vercel) instead of SQLite
  DB_PATH                      SQLite file (default data/asha_saathi.db; /tmp on Vercel)
  SEED_DEMO=1                  load backend/demo_seed.json when the database is empty (default on Vercel)
"""
import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
ON_VERCEL = bool(os.environ.get("VERCEL"))

def _postgres_url():
    # Neon / Vercel Postgres set DATABASE_URL or POSTGRES_URL, or <PREFIX>_URL if a custom prefix was chosen.
    for key in ("DATABASE_URL", "POSTGRES_URL"):
        if os.environ.get(key):
            return os.environ[key]
    for key, val in sorted(os.environ.items()):
        if key.endswith("_URL") and "UNPOOLED" not in key and val.startswith(("postgres://", "postgresql://")):
            return val
    return None


PG_URL = _postgres_url()
SEED = os.environ.get("SEED_DEMO", "1" if ON_VERCEL else "0") == "1"
# Vercel functions can only write to /tmp, and that disk is temporary.
DB = Path(os.environ.get("DB_PATH", "/tmp/asha_saathi.db" if ON_VERCEL else ROOT / "data" / "asha_saathi.db"))

if PG_URL:
    import psycopg
    from psycopg.rows import dict_row
else:
    DB.parent.mkdir(parents=True, exist_ok=True)

# Load protocol definition
PROTOCOL_PATH = ROOT / "backend" / "protocols" / "asha_anc_visit.json"
with open(PROTOCOL_PATH, encoding="utf-8") as f:
    PROTOCOL = json.load(f)

app = FastAPI(title="ASHA Saathi PHC API")


class _Conn:
    """Runs the same '?'-style SQL on SQLite or Postgres."""

    def __init__(self, con):
        self.con = con

    def execute(self, sql, params=()):
        return self.con.execute(sql.replace("?", "%s") if PG_URL else sql, params)

    def value(self, sql, params=()):
        return self.execute(sql, params).fetchone()["n"]


@contextmanager
def db():
    if PG_URL:
        con = psycopg.connect(PG_URL, row_factory=dict_row)
    else:
        con = sqlite3.connect(DB)
        con.row_factory = sqlite3.Row
    try:
        yield _Conn(con)
        con.commit()
    finally:
        con.close()


with db() as con:
    con.execute("""CREATE TABLE IF NOT EXISTS beneficiaries (id TEXT PRIMARY KEY, asha_id TEXT, asha_name TEXT, village TEXT,
        type TEXT, name TEXT, data TEXT, updated_at TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS visits (id TEXT PRIMARY KEY, beneficiary_id TEXT, asha_id TEXT, level TEXT,
        created_at TEXT, synced_at TEXT, status TEXT DEFAULT 'New', data TEXT)""")
    con.execute(f"""CREATE TABLE IF NOT EXISTS alerts (id {'SERIAL PRIMARY KEY' if PG_URL else 'INTEGER PRIMARY KEY AUTOINCREMENT'},
        visit_id TEXT, sent_at TEXT, recipient TEXT, message TEXT)""")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Asha(BaseModel):
    id: str
    name: str
    village: str = ""
    phc: str = ""


class SyncIn(BaseModel):
    asha: Asha
    beneficiaries: list[dict] = []
    visits: list[dict] = []


@app.post("/api/sync")
def sync(body: SyncIn):
    alerts = 0
    with db() as con:
        for b in body.beneficiaries:
            con.execute("""INSERT INTO beneficiaries VALUES (?,?,?,?,?,?,?,?)
                ON CONFLICT(id) DO UPDATE SET data=excluded.data, name=excluded.name, village=excluded.village, updated_at=excluded.updated_at""",
                        (b["id"], body.asha.id, body.asha.name, b.get("village", body.asha.village), b.get("type"), b.get("name"), json.dumps(b), now()))
        for v in body.visits:
            new = con.execute("SELECT 1 FROM visits WHERE id=?", (v["id"],)).fetchone() is None
            con.execute("""INSERT INTO visits (id, beneficiary_id, asha_id, level, created_at, synced_at, data) VALUES (?,?,?,?,?,?,?)
                ON CONFLICT(id) DO NOTHING""",
                        (v["id"], v["beneficiaryId"], body.asha.id, v["level"], v["createdAt"], now(), json.dumps(v)))
            if new and v["level"] == "RED":
                ben = con.execute("SELECT name, village FROM beneficiaries WHERE id=?", (v["beneficiaryId"],)).fetchone()
                who = f"{ben['name']}, {ben['village']}" if ben else "beneficiary"
                reason = v["reasons"][0]["en"] if v.get("reasons") else "danger sign"
                msg = f"ASHA Saathi RED alert: {who}. {reason}. ASHA {body.asha.name}. Please expect referral today."
                # Prototype: alert is logged here; production sends it through an SMS / WhatsApp gateway.
                con.execute("INSERT INTO alerts (visit_id, sent_at, recipient, message) VALUES (?,?,?,?)",
                            (v["id"], now(), "Medical Officer + ANM", msg))
                alerts += 1
    return {"ok": True, "beneficiaries": len(body.beneficiaries), "visits": len(body.visits), "alerts": alerts}


def seed_demo():
    """Hosted demos lose their data on restart, so they reload fictional demo visits when empty."""
    with db() as con:
        if con.value("SELECT COUNT(*) AS n FROM visits"):
            return
    for p in json.loads((ROOT / "backend" / "demo_seed.json").read_text(encoding="utf8")):
        for v in p["visits"]:
            v["createdAt"] = (datetime.now(timezone.utc) - timedelta(hours=v.get("hoursAgo", 0))).isoformat(timespec="seconds")
        sync(SyncIn(**p))


if SEED:
    seed_demo()

LATEST = "v.created_at = (SELECT MAX(created_at) FROM visits v2 WHERE v2.beneficiary_id = v.beneficiary_id)"


@app.get("/api/cases")
def cases():
    """Latest visit per beneficiary, highest risk first."""
    with db() as con:
        rows = con.execute(f"""
            SELECT v.*, b.name, b.type, b.village, b.asha_name, b.data AS bdata FROM visits v
            JOIN beneficiaries b ON b.id = v.beneficiary_id
            WHERE {LATEST}
            ORDER BY CASE v.level WHEN 'RED' THEN 0 WHEN 'AMBER' THEN 1 ELSE 2 END, v.created_at DESC""").fetchall()
    out = []
    for r in rows:
        d, b = json.loads(r["data"]), json.loads(r["bdata"])
        out.append({"visitId": r["id"], "name": r["name"], "type": r["type"], "village": r["village"], "asha": r["asha_name"],
                    "level": r["level"], "status": r["status"], "createdAt": r["created_at"], "syncedAt": r["synced_at"],
                    "reasons": d.get("reasons", []), "transcript": d.get("transcript", ""), "fields": d.get("fields", {}),
                    "readiness": d.get("readiness") or _quick_readiness(r["type"], d.get("fields", {}), b),
                    "validation": d.get("validation"),
                    "photoCount": len(d.get("photos", [])),
                    "authorityFlag": bool(d.get("authorityAlert")),
                    "age": b.get("age"), "ageMonths": b.get("ageMonths"), "gestWeeks": b.get("gestWeeks")})
    return out


def _sum(level):
    return f"SUM(CASE WHEN v.level='{level}' THEN 1 ELSE 0 END)"


@app.get("/api/summary")
def summary():
    with db() as con:
        c = {r["level"]: r["n"] for r in con.execute(f"SELECT v.level, COUNT(*) AS n FROM visits v WHERE {LATEST} GROUP BY v.level").fetchall()}
        villages = [{"village": r["village"], "red": int(r["red"]), "amber": int(r["amber"]), "green": int(r["green"])}
                    for r in con.execute(f"""SELECT b.village, {_sum('RED')} AS red, {_sum('AMBER')} AS amber, {_sum('GREEN')} AS green
            FROM visits v JOIN beneficiaries b ON b.id = v.beneficiary_id WHERE {LATEST} GROUP BY b.village ORDER BY red DESC""").fetchall()]
        alerts = [dict(r) for r in con.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT 20").fetchall()]
        return {
            "registered": con.value("SELECT COUNT(*) AS n FROM beneficiaries"),
            "pregnant": con.value("SELECT COUNT(*) AS n FROM beneficiaries WHERE type='pregnant'"),
            "children": con.value("SELECT COUNT(*) AS n FROM beneficiaries WHERE type='child'"),
            "ashas": con.value("SELECT COUNT(DISTINCT asha_id) AS n FROM beneficiaries"),
            "visits": con.value("SELECT COUNT(*) AS n FROM visits"),
            "red": c.get("RED", 0), "amber": c.get("AMBER", 0), "green": c.get("GREEN", 0),
            "openReferrals": con.value("SELECT COUNT(*) AS n FROM visits WHERE level='RED' AND status NOT IN ('Closed','Reached PHC')"),
            "villages": villages, "alerts": alerts,
        }


class StatusIn(BaseModel):
    status: str


@app.patch("/api/visits/{visit_id}")
def set_status(visit_id: str, body: StatusIn):
    if body.status not in {"New", "Called", "Reached PHC", "Closed"}:
        raise HTTPException(400, "bad status")
    with db() as con:
        if con.execute("UPDATE visits SET status=? WHERE id=?", (body.status, visit_id)).rowcount == 0:
            raise HTTPException(404, "visit not found")
    return {"ok": True}


@app.post("/api/demo/reset")
def reset():
    with db() as con:
        for t in ("alerts", "visits", "beneficiaries"):
            con.execute(f"DELETE FROM {t}")
    if SEED:
        seed_demo()
    return {"ok": True}


@app.get("/api/health")
def health():
    return {"ok": True, "database": "postgres" if PG_URL else ("sqlite-tmp" if ON_VERCEL else "sqlite"), "seedDemo": SEED}


# ============================================================================
# Task protocol, validation and dossier endpoints (EY Techathon 7.0, PS-2)
# ============================================================================

@app.get("/api/protocol")
def get_protocol():
    """Return the ASHA task protocol so the app and dashboard share one source of truth."""
    return PROTOCOL


class ValidateIn(BaseModel):
    type: str = Field(pattern="^(pregnant|child)$")
    fields: dict = {}
    profile: dict = {}
    previousVisit: Optional[dict] = None


def _range_issues(fields: dict, btype: str) -> list[dict]:
    out = []
    for rule in PROTOCOL["validation"]["ranges"]:
        if rule["type"] != btype:
            continue
        v = fields.get(rule["field"])
        if v is None:
            continue
        if not (rule["min"] <= v <= rule["max"]):
            out.append({"code": "RANGE_" + rule["field"].upper(), "field": rule["field"], "value": v,
                        "en": f"{rule['en']} (recorded {v} {rule['unit']})", "hi": rule["hi"], "severity": "warning"})
    return out


def _quick_readiness(btype: str, fields: dict, profile: dict) -> str:
    res = validate(ValidateIn(type=btype, fields=fields or {}, profile=profile or {}))
    return res["verdict"]


def _contradiction_issues(fields: dict, profile: dict, prev: Optional[dict], btype: str = "pregnant") -> list[dict]:
    out = []
    raw = str(fields.get("raw", "")).lower()
    for rule in PROTOCOL["validation"]["contradictions"]:
        rid = rule["id"]
        when = rule["when"]
        hit = False
        # DENIAL_VS_HIGHBP: swelling denied in Hinglish/Hindi/Marathi but high BP + headache
        if rid == "DENIAL_VS_HIGHBP":
            denied_swelling = any(w in raw for w in [
                "sujan nahi", "soojan nahi", "swelling nahi", "no swelling",
                "सूजन नहीं", "सूजन नही", "सूजन नाही", "सूज नाही", "सूज नहीं"
            ])
            high_bp = (fields.get("bpSys") or 0) >= 140
            headache = bool(fields.get("headache")) or any(w in raw for w in [
                "sir dard", "sar dard", "सिर दर्द", "सिरदर्द", "डोकेदुखी", "डोकं दुख", "headache"
            ])
            hit = denied_swelling and high_bp and headache
        # WEEKS_REGRESSED: gestation weeks decreased vs previous visit
        elif rid == "WEEKS_REGRESSED":
            if prev:
                prev_gw = prev.get("fields", {}).get("gestWeeks")
                cur_gw = fields.get("gestWeeks")
                hit = prev_gw is not None and cur_gw is not None and cur_gw < prev_gw - (when.get("byAtLeast", 1) - 1)
        # HB_IMPLAUSIBLE_JUMP: Hb jumped > 3 g/dL since previous visit
        elif rid == "HB_IMPLAUSIBLE_JUMP":
            if prev:
                prev_hb = prev.get("fields", {}).get("hb")
                cur_hb = fields.get("hb")
                hit = prev_hb is not None and cur_hb is not None and cur_hb - prev_hb > when.get("value", 3)
        # SAM_BUT_EATING: child MUAC < 11.5 but child eating well
        elif rid == "SAM_BUT_EATING":
            if btype == "child":
                muac = fields.get("muacCm")
                eating_well = any(w in raw for w in [
                    "khana kha raha", "khana theek", "achha kha", "eating well", "eats well",
                    "खाना खा रहा", "खाणी चांगली", "आहार चांगला", "चांगला खात"
                ])
                hit = muac is not None and muac < when.get("value", 11.5) and eating_well
        if hit:
            out.append({"code": rid, "en": rule["en"], "hi": rule["hi"], "severity": rule["severity"]})
    return out


@app.post("/api/validate")
def validate(body: ValidateIn):
    """Apply protocol validation rules to captured fields; returns missing evidence,
    range violations and contradictions, plus a readiness verdict."""
    red = PROTOCOL["readiness"]
    blocking_missing_cfg = red.get("blockingIfMissing", {})
    if isinstance(blocking_missing_cfg, dict):
        need = blocking_missing_cfg.get(body.type, [])
    else:
        need = blocking_missing_cfg
    missing = [f for f in need if body.fields.get(f) is None]
    out_of_range = _range_issues(body.fields, body.type)
    contradictions = _contradiction_issues(body.fields, body.profile, body.previousVisit, body.type)
    blocking_contra = [c for c in contradictions if c["severity"] == "blocking"]
    ready = not missing and not blocking_contra
    return {
        "ok": True,
        "missing": missing,
        "outOfRange": out_of_range,
        "contradictions": contradictions,
        "verdict": "READY" if ready else "NOT_READY",
        "verdictText": red["verdicts"]["READY"] if ready else red["verdicts"]["NOT_READY"],
    }


@app.get("/api/dossier/{visit_id}")
def dossier(visit_id: str):
    """Structured task-completion quality dossier for expert review."""
    with db() as con:
        row = con.execute("""SELECT v.*, b.name, b.type, b.village, b.asha_name, b.data AS bdata
            FROM visits v JOIN beneficiaries b ON b.id = v.beneficiary_id WHERE v.id=?""", (visit_id,)).fetchone()
    if not row:
        raise HTTPException(404, "visit not found")
    d, b = json.loads(row["data"]), json.loads(row["bdata"])
    # Run validation for the dossier
    prev_row = None
    with db() as con:
        prev = con.execute("""SELECT * FROM visits WHERE beneficiary_id=? AND id != ? AND created_at < ?
            ORDER BY created_at DESC LIMIT 1""", (row["beneficiary_id"], visit_id, row["created_at"])).fetchone()
    if prev:
        prev_row = {"fields": json.loads(prev["data"]).get("fields", {})}
    val = validate(ValidateIn(type=row["type"], fields=d.get("fields", {}), profile=b, previousVisit=prev_row))
    return {
        "dossierId": visit_id,
        "task": PROTOCOL["task"],
        "beneficiary": {"id": row["beneficiary_id"], "name": row["name"], "type": row["type"], "village": row["village"], "profile": b},
        "asha": {"id": row["asha_id"], "name": row["asha_name"]},
        "visit": {"createdAt": row["created_at"], "syncedAt": row["synced_at"], "transcript": d.get("transcript", ""),
                  "fields": d.get("fields", {}), "evidence": d.get("evidence", {}), "level": row["level"],
                  "reasons": d.get("reasons", []), "action": d.get("action"),
                  "photoCount": len(d.get("photos", [])), "photoChecks": d.get("photoChecks", []),
                  "authorityAlert": d.get("authorityAlert")},
        "validation": val,
        "expertReview": {"status": row["status"], "required": True, "reviewer": "Medical Officer / ANM",
                         "note": "Decision support only. Final clinical decision rests with the Medical Officer."},
        "auditTrail": {"recordedAt": d.get("createdAt", row["created_at"]), "syncedAt": row["synced_at"],
                       "protocolVersion": PROTOCOL["task"]["version"], "grounding": PROTOCOL["task"]["grounding"],
                       "authorityBoundary": PROTOCOL["task"]["authorityBoundary"]},
    }


# Serves the landing page, ASHA app (/app/) and dashboard (/dashboard/); on Vercel too (see vercel.json).
if (ROOT / "web").is_dir():
    app.mount("/", StaticFiles(directory=ROOT / "web", html=True), name="web")
