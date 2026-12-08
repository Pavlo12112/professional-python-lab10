import pytest

from student_manager.config import Settings


def test_default_settings() -> None:
    settings = Settings()
    assert settings.environment in {"development", "test", "production"}


def test_settings_read_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///other.db")
    settings = Settings()
    assert settings.log_level == "DEBUG"
    assert settings.database_url == "sqlite:///other.db"
