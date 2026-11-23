"""Shared Jinja2 templates for the web layer."""

from pathlib import Path

from fastapi.templating import Jinja2Templates

WEB_ROOT = Path(__file__).resolve().parent
TEMPLATES = Jinja2Templates(directory=str(WEB_ROOT / "templates"))
