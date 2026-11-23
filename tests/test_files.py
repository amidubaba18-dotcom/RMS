"""Upload validation and storage-path tests."""

from __future__ import annotations

import pytest

from app.utils.files import (
    build_storage_key,
    file_extension,
    is_previewable,
    resolve_storage_path,
    safe_filename,
    validate_upload,
)

PDF = b"%PDF-1.7\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n"


def test_valid_pdf_is_accepted_and_hashed():
    mime_type, digest = validate_upload("letter.pdf", PDF)
    assert mime_type == "application/pdf"
    assert len(digest) == 64


def test_executable_extensions_are_rejected():
    with pytest.raises(ValueError):
        validate_upload("payload.exe", b"MZ" + b"\0" * 100)
    with pytest.raises(ValueError):
        validate_upload("script.html", b"<html></html>")


def test_unlisted_extension_is_rejected():
    with pytest.raises(ValueError):
        validate_upload("archive.zip", b"PK\x03\x04" + b"\0" * 100)


def test_content_must_match_the_extension():
    with pytest.raises(ValueError):
        validate_upload("letter.pdf", b"this is not a pdf")


def test_empty_and_oversized_files_are_rejected():
    with pytest.raises(ValueError):
        validate_upload("empty.txt", b"")
    with pytest.raises(ValueError):
        validate_upload("big.txt", b"a" * 2048, max_bytes=1024)


def test_filename_sanitisation_removes_paths_and_controls():
    assert safe_filename(r"..\..\etc\passwd") == "passwd"
    assert safe_filename("report\x00.pdf") == "report.pdf"
    assert safe_filename("") == "unnamed"


def test_storage_key_is_content_addressed_by_uuid():
    key = build_storage_key("records", "ab12cd34-0000", "Scan.PDF")
    assert key == "records/ab/ab12cd34-0000.pdf"
    assert file_extension("Scan.PDF") == "pdf"


def test_storage_path_traversal_is_blocked(tmp_path):
    root = tmp_path / "storage"
    root.mkdir()
    assert resolve_storage_path(root, "records/ab/file.pdf").is_relative_to(
        root.resolve()
    )
    with pytest.raises(ValueError):
        resolve_storage_path(root, "../secrets.txt")


def test_preview_support_is_limited_to_safe_types():
    assert is_previewable("application/pdf")
    assert is_previewable("image/png")
    assert not is_previewable("application/octet-stream")
    assert not is_previewable("text/html")
