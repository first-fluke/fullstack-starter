"""Configuration normalization and schema parity tests."""

import re
from pathlib import Path

from src.lib.config import Settings

_KEY_RE = re.compile(r"^([A-Z][A-Z0-9_]*)=")
_IMPORT_RE = re.compile(r"^#\s*@import\(([^)]+)\)")


def _parse_env_schema(path: Path) -> dict[str, tuple[bool, bool]]:
    """Return {key: (has_description, has_type)} including imported schemas."""
    entries: dict[str, tuple[bool, bool]] = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    for idx, line in enumerate(lines):
        imp = _IMPORT_RE.match(line)
        if imp:
            entries.update(_parse_env_schema((path.parent / imp.group(1)).resolve()))
            continue
        match = _KEY_RE.match(line)
        if not match:
            continue
        comments: list[str] = []
        cursor = idx - 1
        while (
            cursor >= 0
            and lines[cursor].startswith("#")
            and not lines[cursor].startswith("# ---")
        ):
            comments.append(lines[cursor])
            cursor -= 1
        has_type = any("@type=" in c for c in comments)
        has_desc = any(
            not c.lstrip("#").strip().startswith("@") and bool(c.lstrip("#").strip())
            for c in comments
        )
        entries[match.group(1)] = (has_desc, has_type)
    return entries


def test_all_settings_fields_declared_in_env_schema() -> None:
    schema_path = Path(__file__).resolve().parents[1] / ".env.schema"
    schema = _parse_env_schema(schema_path)

    missing = sorted(set(Settings.model_fields) - set(schema))
    assert not missing, f"Settings fields missing from apps/api/.env.schema: {missing}"

    undocumented = [
        key for key in sorted(Settings.model_fields) if not all(schema[key])
    ]
    assert not undocumented, (
        f"apps/api/.env.schema entries missing description or @type: {undocumented}"
    )


def test_redis_url_is_derived_from_cloud_environment() -> None:
    settings = Settings(
        REDIS_HOST="cache.internal",
        REDIS_PORT=6380,
        REDIS_TLS=True,
        REDIS_PASSWORD="password with:/symbols",  # noqa: S106
    )

    assert settings.REDIS_URL == (
        "rediss://:password%20with%3A%2Fsymbols@cache.internal:6380"
    )


def test_explicit_redis_url_takes_precedence() -> None:
    settings = Settings(
        REDIS_URL="redis://explicit.internal:6379",
        REDIS_HOST="ignored.internal",
    )

    assert settings.REDIS_URL == "redis://explicit.internal:6379"


def test_android_certificate_fingerprint_adds_native_webauthn_origin() -> None:
    settings = Settings(
        WEBAUTHN_ORIGINS=["https://example.com"],
        WEBAUTHN_ANDROID_SHA256_CERT_FINGERPRINTS=[
            "00:11:22:33:44:55:66:77:88:99:AA:BB:CC:DD:EE:FF:"
            "00:11:22:33:44:55:66:77:88:99:AA:BB:CC:DD:EE:FF"
        ],
    )

    assert settings.WEBAUTHN_ORIGINS == [
        "https://example.com",
        "android:apk-key-hash:ABEiM0RVZneImaq7zN3u_wARIjNEVWZ3iJmqu8zd7v8",
    ]


def test_invalid_android_certificate_fingerprint_is_rejected() -> None:
    try:
        Settings(WEBAUTHN_ANDROID_SHA256_CERT_FINGERPRINTS=["not-a-fingerprint"])
    except ValueError as error:
        assert "Invalid Android SHA-256 certificate fingerprint" in str(error)
    else:
        raise AssertionError("Expected invalid fingerprint to be rejected")
