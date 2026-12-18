"""Application configuration: one class per environment, chosen by name in the app factory.

Values come from environment variables, with safe defaults for local development.
"""
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))

# The development secret. The production configuration refuses to start with it.
DEFAULT_SECRET_KEY = "dev-secret-change-me"


class BaseConfig:
    """Settings that every environment shares."""

    ENVIRONMENT = "development"
    SECRET_KEY = DEFAULT_SECRET_KEY
    DATA_DIR = os.path.join(BASE_DIR, "data")
    TESTING = False
    DEBUG = False


class DevelopmentConfig(BaseConfig):
    """Local development: the CSV files in data/, the reloader and the debugger."""

    ENVIRONMENT = "development"
    DEBUG = True


class TestingConfig(BaseConfig):
    """Automated tests: every app gets its own empty data folder and a fixed secret."""

    ENVIRONMENT = "testing"
    TESTING = True
    SECRET_KEY = "testing-secret-key"
    DATA_DIR = None  # the factory creates a temporary folder for each test app


class ProductionConfig(BaseConfig):
    """Production: no debugger, and a real SECRET_KEY is required (checked by the factory)."""

    ENVIRONMENT = "production"
    DEBUG = False


CONFIGS = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}

DEFAULT_CONFIG = "development"


def environment_settings():
    """The settings that come from the environment, read when an app is created.

    They are applied on top of the chosen configuration, so the same image or checkout
    can run with a real secret and a data folder outside the source tree.
    """
    settings = {}
    if os.environ.get("SECRET_KEY"):
        settings["SECRET_KEY"] = os.environ["SECRET_KEY"]
    if os.environ.get("DATA_DIR"):
        settings["DATA_DIR"] = os.environ["DATA_DIR"]
    return settings


def get_config(name):
    """Return the configuration class for a name, or raise a clear error."""
    try:
        return CONFIGS[name]
    except KeyError:
        raise ValueError(
            f"Unknown configuration {name!r}. Choose one of: {', '.join(sorted(CONFIGS))}."
        ) from None
