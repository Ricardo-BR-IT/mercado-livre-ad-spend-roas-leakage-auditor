# Mercado Livre Ad-Spend ROAS Leakage Auditor (APIFY)

Automates the reconciliation of Mercado Ads spend against actual net-margin per SKU by cross-referencing real-time campaign costs with organic vs. paid conversion attribution data. It identifies 'zombie' campaigns that drain margin on low-profit SKUs, preventing silent erosion of unit economics.

- **Live Cloud Console & OAuth Install:** https://www.cronorio.com.br/platform-hub/apps/apify/mercado-livre-ad-spend-roas-leakage-auditor
- **REST Execution Endpoint:** `https://www.cronorio.com.br/platform-hub/api/apify/mercado-livre-ad-spend-roas-leakage-auditor/execute`
- **Webhook Receiver:** `https://www.cronorio.com.br/platform-hub/webhooks/apify/mercado-livre-ad-spend-roas-leakage-auditor`
- **Commercial License (Stripe / PIX):** https://www.cronorio.com.br/venture-studio/apps/mercado-livre-ad-spend-roas-leakage-auditor/checkout.php?plan=Pro&amount=79

## Run Tests Locally
```bash
pytest test_handler.py -v
```
