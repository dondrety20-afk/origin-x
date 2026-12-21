# OriginX v2
Dual-engine literary platform: Product 1 uses Grok only and persists versioned stories; Product 2 uses OpenAI only and performs session-only KS1–PhD analysis. Includes FastAPI, PostgreSQL, Alembic, Redis, JWT/email auth, wallet challenge auth, Stripe Checkout/webhook, usage metering, admin metrics, React/Vite and Docker Compose.

## Run
1. Copy .env.example to .env and configure secrets/provider keys.
2. docker compose up --build
3. docker compose exec api alembic upgrade head
4. Visit http://localhost:5173 and http://localhost:8000/docs.

Provider/payment endpoints return configuration errors until keys are configured. Never commit .env. Product 2 text/results are not persisted. Product 1 stories are persisted as immutable numbered versions. Set admin user is_admin in DB before accessing analytics. Use HTTPS/WSS, a strong JWT secret, restricted CORS and a dedicated Solana RPC in production.

Payment note: Stripe webhooks are signature-verified and idempotent. Solana payment settlement should be enabled only after configuring and testing the expected recipient, asset, amount, commitment and replay protection for the chosen payment asset.
