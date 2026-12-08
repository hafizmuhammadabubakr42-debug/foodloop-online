"""Small server-side Supabase REST client for FoodLoop allocation history.
Uses only Python's standard library; secrets remain in Vercel environment variables.
"""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


def configured():
    return bool(os.environ.get("SUPABASE_URL") and os.environ.get("SUPABASE_SERVICE_ROLE_KEY"))


def _request(method, path, payload=None):
    base = os.environ.get("SUPABASE_URL", "").rstrip("/")
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")
    if not base or not key:
        raise RuntimeError("Supabase is not configured. Check SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in Vercel.")
    url = base + "/rest/v1/" + path
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {
        "apikey": key,
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if method == "POST":
        headers["Prefer"] = "return=representation"
    req = Request(url, data=body, headers=headers, method=method)
    try:
        with urlopen(req, timeout=12) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else []
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError("Supabase request failed (" + str(exc.code) + "): " + detail[:500]) from exc
    except URLError as exc:
        raise RuntimeError("Could not connect to Supabase: " + str(exc.reason)) from exc


def list_allocations(role, user):
    query = "allocation_history?select=allocation_id,donation_id,item,donor,organization,quantity,unit,allocated_at,status&order=allocated_at.desc"
    if role == "organization":
        query += "&organization=eq." + quote(user.get("name", ""), safe="")
    elif role == "donor":
        query += "&donor=eq." + quote(user.get("donor", ""), safe="")
    rows = _request("GET", query)
    return [{
        "id": row.get("allocation_id"),
        "donation_id": row.get("donation_id"),
        "item": row.get("item"),
        "donor": row.get("donor") or "",
        "organization": row.get("organization"),
        "quantity": row.get("quantity"),
        "unit": row.get("unit") or "",
        "allocated_at": row.get("allocated_at"),
        "status": row.get("status") or "Allocated",
    } for row in rows]


def save_allocation(record):
    payload = {
        "allocation_id": record["id"],
        "donation_id": record["donation_id"],
        "item": record["item"],
        "donor": record.get("donor") or "",
        "organization": record["organization"],
        "quantity": record["quantity"],
        "unit": record.get("unit") or "",
        "allocated_at": record["allocated_at"],
        "status": record.get("status") or "Allocated",
    }
    _request("POST", "allocation_history", payload)
    return record


def clear_allocations():
    """Clear demo allocation history when the owner resets the demo."""
    _request("DELETE", "allocation_history?allocation_id=not.is.null")
