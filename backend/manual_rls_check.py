import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

email = input("Enter test user email: ")
password = input("Enter test user password: ")

response = supabase.auth.sign_in_with_password({
    "email": email,
    "password": password
})

print("Login successful!")
print("User ID:", response.user.id)

profiles = (
    supabase.table("profiles")
    .select("id, display_name")
    .execute()
)

print("Visible profiles:", profiles.data)