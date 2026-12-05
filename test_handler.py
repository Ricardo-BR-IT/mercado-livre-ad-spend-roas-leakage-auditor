import pytest
from datetime import datetime
from handler import execute_action, handle_webhook

@pytest.fixture
def tenant_ctx():
    return {"tenant_id": "tenant_123", "access_token": "mock_token"}

def test_sync_ads_performance_data_invariants(tenant_ctx):
    payload = {
        "seller_id": "ML-998273645",
        "campaign_ids": ["CMP-10293", "CMP-88271"],
        "target_roas_threshold": 4.5,
        "include_logistics_costs": True,
        "currency": "BRL",
        "report_email": "finance@merchant.com"
    }
    result = execute_action("sync_ads_performance_data", payload, tenant_ctx)
    
    assert result["status"] == "synced"
    assert result["records_processed"] == 2
    assert "timestamp" in result
    # Verify timestamp is recent
    assert datetime.fromisoformat(result["timestamp"]).date() == datetime.utcnow().date()

def test_calculate_sku_net_margin_edge_cases(tenant_ctx):
    # Test high margin
    payload_high = {
        "seller_id": "ML-123456789",
        "sku": "SKU-A",
        "revenue": 1000.0,
        "ad_spend": 100.0,
        "cogs": 200.0,
        "marketplace_fee": 0.10
    }
    res_high = execute_action("calculate_sku_net_margin", payload_high, tenant_ctx)
    assert res_high["net_margin"] == 600.0
    assert res_high["is_profitable"] is True

    # Test negative margin (loss)
    payload_low = {
        "seller_id": "ML-123456789",
        "sku": "SKU-B",
        "revenue": 100.0,
        "ad_spend": 50.0,
        "cogs": 60.0,
        "marketplace_fee": 0.10
    }
    res_low = execute_action("calculate_sku_net_margin", payload_low, tenant_ctx)
    assert res_low["net_margin"] == -20.0
    assert res_low["is_profitable"] is False

def test_generate_leakage_report_integrity(tenant_ctx):
    payload = {
        "seller_id": "ML-555555555",
        "campaign_ids": ["C1", "C2"],
        "currency": "USD"
    }
    report = execute_action("generate_leakage_report", payload, tenant_ctx)
    
    assert "checksum" in report
    assert report["currency"] == "USD"
    assert len(report["leakage_items"]) == 2
    assert report["total_eroded_margin"] == 501.0
    # Verify checksum is a hex string
    assert int(report["checksum"], 16) > 0

def test_handle_webhook_logic(tenant_ctx):
    # Test order creation event
    order_payload = {
        "seller_id": "ML-111222333",
        "total_amount": 500.0,
        "cogs": 100.0,
        "ad_spend": 50.0
    }
    response = handle_webhook("orders/paid", order_payload, tenant_ctx)
    
    assert response["handled"] is True
    assert response["event_type"] == "orders/paid"
    assert response["data"]["sku"] is None
    assert response["data"]["net_margin"] == 270.0

    # Test payment failure event
    fail_response = handle_webhook("invoice.payment_failed", {}, tenant_ctx)
    assert fail_response["handled"] is True
    assert fail_response["data"]["action_required"] is True

def test_invalid_seller_id_resilience(tenant_ctx):
    payload = {"seller_id": "INVALID-ID"}
    with pytest.raises(ValueError, match="Invalid seller_id format."):
        execute_action("sync_ads_performance_data", payload, tenant_ctx)

def test_unknown_action_handling(tenant_ctx):
    payload = {"seller_id": "ML-000000000"}
    result = execute_action("unknown_action_name", payload, tenant_ctx)
    assert result["status"] == "unknown_action"
    assert result["action"] == "unknown_action_name"

def test_zero_value_resilience(tenant_ctx):
    payload = {
        "seller_id": "ML-000000000",
        "revenue": 0.0,
        "ad_spend": 0.0,
        "cogs": 0.0
    }
    result = execute_action("calculate_sku_net_margin", payload, tenant_ctx)
    assert result["net_margin"] == 0.0
    assert result["is_profitable"] is False