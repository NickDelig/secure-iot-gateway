
import json
import re

from pathlib import Path


PROFILE_DIR = Path(__file__).parent / "profiles"


class ProfileError(Exception):
    """Raised when a device profile is missing or invalid."""


def load_profile(profile_id: str) -> dict:
    """Load and validate a device profile."""

    # Prevent path traversal and unexpected filenames.
    if not isinstance(profile_id, str) or not re.fullmatch(
        r"[a-zA-Z0-9_-]+", profile_id
    ):
        raise ProfileError("Invalid profile ID.")

    profile_path = PROFILE_DIR / f"{profile_id}.json"

    try:
        with profile_path.open("r", encoding="utf-8") as file:
            profile = json.load(file)

    except FileNotFoundError:
        raise ProfileError("Profile not found.")

    except json.JSONDecodeError:
        raise ProfileError("Profile contains invalid JSON.")

    if not isinstance(profile, dict):
        raise ProfileError("Profile must be a JSON object.")

    if profile.get("profile_id") != profile_id:
        raise ProfileError("Profile ID does not match its filename.")

    if not isinstance(profile.get("device_type"), str):
        raise ProfileError("Invalid device type.")

    allowed_api = profile.get("allowed_api")

    if not isinstance(allowed_api, list):
        raise ProfileError("Invalid API permissions.")

    for rule in allowed_api:
        if not isinstance(rule, dict):
            raise ProfileError("Invalid API permission rule.")

        if not isinstance(rule.get("method"), str):
            raise ProfileError("Invalid HTTP method.")

        if not isinstance(rule.get("path"), str):
            raise ProfileError("Invalid API path.")

    return profile


def is_api_allowed(
    profile: dict,
    method: str,
    path: str
) -> bool:
    """Check whether an API request is permitted by a profile."""

    method = method.upper()

    for rule in profile.get("allowed_api", []):

        if (
            rule["method"].upper() == method
            and rule["path"] == path
        ):
            return True

    return False
