"""Typed, secret-safe environment configuration."""
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)
    app_env: str = "development"
    log_level: str = "INFO"
    symbol: str = "ETHUSDT"
    candle_interval: str = "1m"
    prediction_horizon_minutes: int = Field(15, gt=0)
    neutral_threshold_pct: float = Field(0.10, ge=0)
    binance_rest_base_url: str = "https://data-api.binance.vision"
    binance_ws_base_url: str = "wss://data-stream.binance.vision/ws"
    binance_archive_base_url: str = "https://data.binance.vision"
    binance_api_key: SecretStr | None = None
    binance_api_secret: SecretStr | None = None
    database_url: SecretStr | None = None
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "eth_prediction"
    postgres_user: str = "eth_app"
    postgres_password: SecretStr | None = None
    postgres_sslmode: str = "prefer"
    confluent_bootstrap_servers: str | None = None
    confluent_api_key: SecretStr | None = None
    confluent_api_secret: SecretStr | None = None
    confluent_security_protocol: str = "SASL_SSL"
    confluent_sasl_mechanism: str = "PLAIN"
    confluent_topic: str = "eth.market.1m"
    confluent_consumer_group: str = "eth-postgres-consumer-v1"
    historical_symbol: str = "ETHUSDT"
    historical_interval: str = "1m"
    historical_years: int = 6
    model_type: str = "logistic_regression"
    model_dir: Path = Path("artifacts/models")
    backtest_fee_bps: float = 10
    backtest_slippage_bps: float = 5
    fx_base: str = "USD"
    fx_quote: str = "KES"
    fx_api_url: str = "https://open.er-api.com/v6/latest/USD"

    def postgres_dsn(self) -> str:
        if self.database_url and self.database_url.get_secret_value():
            return self.database_url.get_secret_value()
        password = quote_plus(self.postgres_password.get_secret_value()) if self.postgres_password else ""
        auth = f"{quote_plus(self.postgres_user)}:{password}"
        return f"postgresql://{auth}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}?sslmode={self.postgres_sslmode}"

@lru_cache
def get_settings() -> Settings:
    return Settings()

