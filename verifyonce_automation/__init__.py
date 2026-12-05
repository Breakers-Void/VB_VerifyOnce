"""VerifyOnce document automation package.

Framework-independent: no Flask, Supabase, authentication, or database access.
"""
from .pipeline import process_document, process_text

__all__ = ["process_document", "process_text"]
