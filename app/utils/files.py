"""Upload validation and storage-path helpers."""

from __future__ import annotations

import hashlib
import mimetypes
import re
from pathlib import Path

import filetype

DEFAULT_ALLOWED_EXTENSIONS = {
    "pdf",
    "png",
    "jpg",
    "jpeg",
    "webp",
    "docx",
    "xlsx",
    "csv",
    "txt",
}
PREVIEWABLE_MIME_TYPES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/webp",
}
UNSAFE_EXTENSIONS = {
    "exe",
    "dll",
    "bat",
    "cmd",
    "ps1",
    "js",
    "mjs",
    "html",
    "htm",
    "svg",
    "php",
    "py",
    "sh",
    "jar",
    "msi",
    "vbs",
}


def safe_filename(filename: str) -> str:
    """Return a display-safe filename without path components."""
    name = Path(filename).name.strip()
    name = re.sub(r"[\x00-\x1f\x7f]", "", name)
    name = name.replace("\\", "_").replace("/", "_")
    return name[:255] or "unnamed"


def file_extension(filename: str) -> str:
    return Path(filename).suffix.lower().lstrip(".")


def validate_upload(
    filename: str,
    content: bytes,
    *,
    allowed_extensions: set[str] | None = None,
    max_bytes: int = 25 * 1024 * 1024,
) -> tuple[str, str]:
    """Validate an upload and return ``(mime_type, sha256)``.

    Raises ``ValueError`` with a user-safe message when validation fails.
    """
    allowed = allowed_extensions or DEFAULT_ALLOWED_EXTENSIONS
    extension = file_extension(filename)
    if not extension:
        raise ValueError("The file has no extension.")
    if extension in UNSAFE_EXTENSIONS:
        raise ValueError("This file type is not permitted.")
    if extension not in allowed:
        raise ValueError(f"Files of type .{extension} are not permitted.")
    if len(content) == 0:
        raise ValueError("The file is empty.")
    if len(content) > max_bytes:
        raise ValueError("The file exceeds the maximum upload size.")

    detected = filetype.guess(content)
    detected_mime = detected.mime if detected else None
    guessed_mime = mimetypes.guess_type(filename)[0]

    if detected_mime and guessed_mime and detected_mime != guessed_mime:
        # Some formats have equivalent MIME aliases; only reject clear mismatches.
        if not _compatible_mime(detected_mime, guessed_mime):
            raise ValueError("The file content does not match its extension.")

    if extension == "pdf" and not content.startswith(b"%PDF-"):
        raise ValueError("The file is not a valid PDF.")

    mime_type = detected_mime or guessed_mime or "application/octet-stream"
    digest = hashlib.sha256(content).hexdigest()
    return mime_type, digest


def _compatible_mime(left: str, right: str) -> bool:
    aliases = {
        "image/jpg": "image/jpeg",
        "application/x-pdf": "application/pdf",
        "text/x-csv": "text/csv",
    }
    return aliases.get(left, left) == aliases.get(right, right)


def storage_key(original_filename: str, *, prefix: str = "records") -> str:
    """Generate a relative storage key. The caller supplies a UUID stem."""
    raise NotImplementedError("Use build_storage_key with an explicit UUID.")


def build_storage_key(prefix: str, unique_id: str, original_filename: str) -> str:
    extension = file_extension(original_filename)
    safe_prefix = re.sub(r"[^a-zA-Z0-9_-]", "", prefix) or "files"
    suffix = f".{extension}" if extension else ""
    return f"{safe_prefix}/{unique_id[:2]}/{unique_id}{suffix}"


def resolve_storage_path(root: Path, relative_key: str) -> Path:
    root = root.resolve()
    candidate = (root / relative_key).resolve()
    if not candidate.is_relative_to(root):
        raise ValueError("Invalid storage path.")
    return candidate


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def is_previewable(mime_type: str) -> bool:
    return mime_type in PREVIEWABLE_MIME_TYPES
