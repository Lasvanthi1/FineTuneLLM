import json
from pathlib import Path
import sys

APP_NAME = "AdminConsoleApp"  # change to your app name
JSON_NAME = ("default_environments.json")

def get_documents_dir() -> Path:
    d = Path.home() / "Documents" / APP_NAME
    d.mkdir(parents=True, exist_ok=True)
    return d / JSON_NAME

def get_app_data_dir() -> Path:
    d = get_documents_dir() / APP_NAME
    d.mkdir(parents=True, exist_ok=True)
    return d

def get_json_path() -> Path:
    return get_app_data_dir() / JSON_NAME




def resource_path(relative_path: str) -> Path:
    """
    Works for dev + PyInstaller.
    """
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / relative_path
    return Path(__file__).resolve().parent / relative_path

def ensure_json_exists():
    target = get_json_path()
    if target.exists():
        return

    # Default file bundled with app
    default_path = resource_path("default_environments.json")
    if default_path.exists():
        target.write_bytes(default_path.read_bytes())
    else:
        # fallback: create empty structure
        target.write_text(json.dumps({"SAC_TENANT": {}}, indent=4), encoding="utf-8")
