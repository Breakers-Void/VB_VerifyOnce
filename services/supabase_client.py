import os
from functools import lru_cache

from supabase import create_client


@lru_cache(maxsize=1)
def get_supabase_client():
    """Return a reusable Supabase client using server-side environment variables."""
    url = os.getenv("SUPABASE_URL")
    secret_key = os.getenv("SUPABASE_SECRET_KEY")

    if not url or not secret_key:
        raise RuntimeError(
            "Supabase is not configured. Set SUPABASE_URL and "
            "SUPABASE_SECRET_KEY in the server environment."
        )

    return create_client(url, secret_key)
