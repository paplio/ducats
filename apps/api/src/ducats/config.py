from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DUCATS_", extra="ignore")

    database_url: str = "sqlite+pysqlite:///./ducats.db"
    mode: str = "paper"
    kill_switch: bool = False
    max_loss_per_trade: float = 1000.0
    max_daily_loss: float = 2000.0
    max_trades_per_day: int = 5
    max_open_positions: int = 3


settings = Settings()
