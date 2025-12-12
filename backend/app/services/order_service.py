import json
from pathlib import Path
from typing import Optional, Dict, Any

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "mock_orders.json"

def _load_orders():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def find_order(order_id: Optional[str] = None,
               phone: Optional[str] = None,
               email: Optional[str] = None) -> Optional[Dict[str, Any]]:
    orders = _load_orders()

    def norm(x: Optional[str]) -> Optional[str]:
        return x.strip().lower() if isinstance(x, str) else None

    oid = norm(order_id)
    ph = phone.strip() if isinstance(phone, str) else None
    em = norm(email)

    for o in orders:
        if oid and norm(o.get("order_id")) == oid:
            return o
        if ph and o.get("customer_phone") == ph:
            return o
        if em and norm(o.get("customer_email")) == em:
            return o

    return None
