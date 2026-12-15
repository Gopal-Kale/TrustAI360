
import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client, Client


# Find backend folder
BASE_DIR = Path(__file__).resolve().parent

# Load .env file
load_dotenv(BASE_DIR / ".env")


# Read credentials
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SUPABASE_PUBLISHABLE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY")


# Validate credentials
if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Supabase credentials are missing.")

if not SUPABASE_PUBLISHABLE_KEY:
    raise RuntimeError("Supabase publishable key is missing.")


# Admin/server-side Supabase client
# Keep this for existing server-side operations.
supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


# Create a user-authenticated Supabase client
def get_user_supabase_client(access_token: str) -> Client:

    if not access_token or not access_token.strip():
        raise ValueError("User access token is required.")

    user_client: Client = create_client(
        SUPABASE_URL,
        SUPABASE_PUBLISHABLE_KEY
    )

    # Forward the authenticated user's JWT to PostgREST.
    # Supabase RLS policies will identify the user using auth.uid().
    user_client.postgrest.auth(access_token)

    return user_client
