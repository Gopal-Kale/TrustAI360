
import importlib
import sys
from unittest.mock import MagicMock, patch

import pytest


def load_database_module(env_values):
    """Import database.py with controlled environment variables."""

    with patch.dict("os.environ", env_values, clear=True):
        with patch("dotenv.load_dotenv"):
            sys.modules.pop("database", None)
            import database
            return importlib.reload(database)


def test_database_creates_admin_client():
    env = {
        "SUPABASE_URL": "https://example.supabase.co",
        "SUPABASE_KEY": "test-service-key",
        "SUPABASE_PUBLISHABLE_KEY": "test-publishable-key",
    }

    mock_client = MagicMock()

    with patch("dotenv.load_dotenv"):
        with patch("supabase.create_client", return_value=mock_client) as mock_create:
            with patch.dict("os.environ", env, clear=True):
                sys.modules.pop("database", None)
                import database

                assert database.supabase is mock_client
                mock_create.assert_called_once_with(
                    env["SUPABASE_URL"],
                    env["SUPABASE_KEY"],
                )


def test_database_missing_supabase_url():
    env = {
        "SUPABASE_KEY": "test-service-key",
        "SUPABASE_PUBLISHABLE_KEY": "test-publishable-key",
    }

    with patch.dict("os.environ", env, clear=True):
        with patch("dotenv.load_dotenv"):
            sys.modules.pop("database", None)

            with pytest.raises(RuntimeError, match="Supabase credentials are missing"):
                import database


def test_database_missing_supabase_key():
    env = {
        "SUPABASE_URL": "https://example.supabase.co",
        "SUPABASE_PUBLISHABLE_KEY": "test-publishable-key",
    }

    with patch.dict("os.environ", env, clear=True):
        with patch("dotenv.load_dotenv"):
            sys.modules.pop("database", None)

            with pytest.raises(RuntimeError, match="Supabase credentials are missing"):
                import database


def test_database_missing_publishable_key():
    env = {
        "SUPABASE_URL": "https://example.supabase.co",
        "SUPABASE_KEY": "test-service-key",
    }

    with patch.dict("os.environ", env, clear=True):
        with patch("dotenv.load_dotenv"):
            sys.modules.pop("database", None)

            with pytest.raises(RuntimeError, match="Supabase publishable key is missing"):
                import database


def test_get_user_supabase_client_success():
    env = {
        "SUPABASE_URL": "https://example.supabase.co",
        "SUPABASE_KEY": "test-service-key",
        "SUPABASE_PUBLISHABLE_KEY": "test-publishable-key",
    }

    mock_client = MagicMock()

    with patch("dotenv.load_dotenv"):
        with patch("supabase.create_client", return_value=mock_client):
            with patch.dict("os.environ", env, clear=True):
                sys.modules.pop("database", None)
                import database

                result = database.get_user_supabase_client("valid-test-token")

                assert result is mock_client
                mock_client.postgrest.auth.assert_called_once_with(
                    "valid-test-token"
                )


@pytest.mark.parametrize("token", ["", " ", "   ", None])
def test_get_user_supabase_client_invalid_token(token):
    env = {
        "SUPABASE_URL": "https://example.supabase.co",
        "SUPABASE_KEY": "test-service-key",
        "SUPABASE_PUBLISHABLE_KEY": "test-publishable-key",
    }

    with patch("dotenv.load_dotenv"):
        with patch("supabase.create_client") as mock_create:
            with patch.dict("os.environ", env, clear=True):
                sys.modules.pop("database", None)
                import database

                with pytest.raises(
                    ValueError,
                    match="User access token is required",
                ):
                    database.get_user_supabase_client(token)

                mock_create.assert_called_once()
