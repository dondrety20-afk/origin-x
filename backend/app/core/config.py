from pydantic_settings import BaseSettings,SettingsConfigDict
class Settings(BaseSettings):
    model_config=SettingsConfigDict(env_file=".env",extra="ignore")
    app_env:str="development"
    database_url:str="postgresql+asyncpg://originx:originx@localhost:5432/originx"
    redis_url:str="redis://localhost:6379/0"
    jwt_secret:str="unsafe-development-secret-change-me"
    jwt_expire_minutes:int=60
    cors_origins:str="http://localhost:5173"
    grok_api_key:str=""
    grok_base_url:str="https://api.x.ai/v1"
    grok_model:str="grok-3"
    openai_api_key:str=""
    openai_model:str="gpt-4.1"
    stripe_secret_key:str=""
    stripe_webhook_secret:str=""
    stripe_success_url:str="http://localhost:5173/billing/success"
    stripe_cancel_url:str="http://localhost:5173/billing/cancel"
    solana_rpc_url:str="https://api.mainnet-beta.solana.com"
    solana_treasury_address:str=""
    solana_token_mint:str=""
    solana_expected_lamports:int=100000000
settings=Settings()
