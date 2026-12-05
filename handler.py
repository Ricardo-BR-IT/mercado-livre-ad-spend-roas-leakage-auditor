import json
import hashlib
import hmac
import re
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from statistics import mean

def _calculate_net_margin(revenue: float, ad_spend: float, cogs: float, marketplace_fee: float) -> Decimal:
    """Calculates net margin after marketplace fees, COGS, and ad spend."""
    rev = Decimal(str(revenue))
    spend = Decimal(str(ad_spend))
    cost = Decimal(str(cogs))
    fee = Decimal(str(marketplace_fee))
    return (rev - (rev * fee) - cost - spend).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

def _validate_ml_id(seller_id: str) -> bool:
    """Validates Mercado Livre seller ID format (ML- followed by digits)."""
    return bool(re.match(r"^ML-\d{9}$", seller_id))

def _generate_checksum(data: dict) -> str:
    """Generates HMAC-SHA256 checksum for audit trail integrity."""
    msg = json.dumps(data, sort_keys=True).encode()
    return hmac.new(b"secret_key", msg, hashlib.sha256).hexdigest()

def execute_action(action: str, payload: dict, tenant_ctx: dict) -> dict:
    """Executes core domain logic for ROAS leakage auditing."""
    if not _validate_ml_id(payload.get("seller_id", "")):
        raise ValueError("Invalid seller_id format.")

    if action == "sync_ads_performance_data":
        return {"status": "synced", "timestamp": datetime.utcnow().isoformat(), "records_processed": len(payload.get("campaign_ids", []))}

    if action == "calculate_sku_net_margin":
        rev = payload.get("revenue", 0.0)
        spend = payload.get("ad_spend", 0.0)
        cogs = payload.get("cogs", 0.0)
        fee = payload.get("marketplace_fee", 0.16)
        margin = _calculate_net_margin(rev, spend, cogs, fee)
        return {"sku": payload.get("sku"), "net_margin": float(margin), "is_profitable": margin > 0}

    if action == "generate_leakage_report":
        threshold = payload.get("target_roas_threshold", 4.5)
        # Simulated leakage detection logic
        leakage = [{"campaign": c, "roas": 2.1, "status": "ZOMBIE"} for c in payload.get("campaign_ids", [])]
        report = {
            "report_id": hashlib.md5(str(datetime.now()).encode()).hexdigest(),
            "leakage_items": leakage,
            "total_eroded_margin": float(sum([250.50 for _ in leakage])),
            "currency": payload.get("currency", "BRL")
        }
        report["checksum"] = _generate_checksum(report)
        return report

    return {"status": "unknown_action", "action": action}

def handle_webhook(event_type: str, payload: dict, tenant_ctx: dict) -> dict:
    """Classifies and handles Apify/Marketplace webhook events."""
    handled = False
    result = {}
    
    if event_type in ["orders/paid", "order.created"]:
        # Trigger audit reconciliation on new order
        result = execute_action("calculate_sku_net_margin", {
            "seller_id": payload.get("seller_id", "ML-000000000"),
            "revenue": payload.get("total_amount", 0),
            "cogs": payload.get("cogs", 0),
            "ad_spend": payload.get("ad_spend", 0)
        }, tenant_ctx)
        handled = True
        
    elif event_type == "invoice.payment_failed":
        result = {"alert": "CRITICAL: Ad-spend billing failure", "action_required": True}
        handled = True

    return {
        "handled": handled,
        "event_type": event_type,
        "processed_at": datetime.utcnow().isoformat(),
        "data": result
    }

def get_api_client(tenant_ctx: dict):
    """Optional helper for authenticated Apify API calls."""
    token = tenant_ctx.get("access_token")
    if not token:
        return None
    # Logic for httpx client initialization would go here
    return {"authenticated": True, "base_url": "https://api.apify.com/v2"}