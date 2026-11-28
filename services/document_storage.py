from services.supabase_client import get_supabase_client

BUCKET_NAME = "citizen-documents"


def upload_document(file, storage_path, content_type):
    """
    Upload a document to the private bucket.
    Returns its storage path, not a public URL.

    Call this only after the Flask API has authenticated the citizen,
    checked ownership, validated the file type and enforced a size limit.
    """
    if file is None or not storage_path or not content_type:
        raise ValueError("File, storage path and content type are required.")

    file_bytes = file.read()
    if not file_bytes:
        raise ValueError("Cannot upload an empty file.")

    supabase = get_supabase_client()
    supabase.storage.from_(BUCKET_NAME).upload(
        path=storage_path,
        file=file_bytes,
        file_options={
            "content-type": content_type,
            "upsert": "false",
        },
    )
    return storage_path


def delete_document(storage_path):
    """Delete a document from the private bucket by its storage path."""
    if not storage_path:
        raise ValueError("Storage path is required.")

    supabase = get_supabase_client()
    supabase.storage.from_(BUCKET_NAME).remove([storage_path])
    return True
