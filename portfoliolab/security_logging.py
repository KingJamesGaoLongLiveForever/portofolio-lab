"""
OWASP-aligned security event stream (JSON Lines on stderr by default).

See docs/log_design.md. Emissions must never raise into request handling.
"""

from __future__ import annotations

import json
import logging
import re
import uuid
from datetime import datetime, timezone
from typing import Any

from flask import Flask, current_app, g, has_request_context, request
from flask_login import current_user

_LOGGER = logging.getLogger("portfoliolab.security")
_LOGGER.setLevel(logging.INFO)
_LOGGER.propagate = False

_APP_NAME = "PortfolioLab"
_stderr_handler_added = False
_file_handler_paths: set[str] = set()


def sanitize_free_text(value: str | None, max_len: int = 200) -> str:
    """Reduce log-injection risk: collapse whitespace, strip CR/LF."""
    if value is None:
        return ""
    s = str(value).replace("\r", " ").replace("\n", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s[:max_len]


def _utc_iso_ms() -> str:
    return (
        datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )


def _request_fields() -> dict[str, Any]:
    out: dict[str, Any] = {
        "request_id": getattr(g, "request_id", None),
        "method": None,
        "path": None,
        "remote_addr": None,
        "host": None,
        "user_agent": None,
    }
    if not has_request_context():
        return out
    out["method"] = request.method
    out["path"] = request.path
    out["remote_addr"] = request.remote_addr
    out["host"] = request.host
    ua = request.headers.get("User-Agent", "")
    out["user_agent"] = sanitize_free_text(ua, 120) or None
    return out


def _actor_user_id() -> int | None:
    try:
        if current_user.is_authenticated:
            return int(current_user.id)
    except Exception:
        return None
    return None


def emit_security_event(
    *,
    event_type: str,
    severity: str,
    component: str,
    action: str,
    result: str,
    description: str,
    reason: str | None = None,
    object_ref: str | None = None,
    reason_code: str | None = None,
    http_status: int | None = None,
    user_id: int | None = None,
    app_version: str | None = None,
) -> None:
    """Emit one JSON object as a single log line (stderr by default)."""
    try:
        if app_version is None:
            try:
                app_version = str(current_app.config.get("APP_VERSION") or "")
            except RuntimeError:
                app_version = ""
        if not app_version:
            app_version = None
        uid = user_id if user_id is not None else _actor_user_id()
        rf = _request_fields()
        payload: dict[str, Any] = {
            "ts": _utc_iso_ms(),
            "app": _APP_NAME,
            "security_relevant": True,
            "event_type": event_type,
            "severity": severity,
            "component": component,
            "action": action,
            "object": object_ref,
            "result": result,
            "description": sanitize_free_text(description, 300),
            "reason": sanitize_free_text(reason, 200) if reason else None,
            "reason_code": reason_code,
            "http_status": http_status,
            "user_id": uid,
            "request_id": rf["request_id"],
            "method": rf["method"],
            "path": rf["path"],
            "remote_addr": rf["remote_addr"],
            "host": rf["host"],
            "user_agent": rf["user_agent"],
        }
        if app_version:
            payload["app_version"] = app_version
        # Drop Nones for compact lines
        payload = {k: v for k, v in payload.items() if v is not None}
        _LOGGER.info(json.dumps(payload, ensure_ascii=False))
    except Exception:
        pass


def init_security_logging(app: Flask) -> None:
    """Request correlation id + optional file sink + 403 logging."""
    global _stderr_handler_added, _file_handler_paths

    @app.before_request
    def _assign_request_id() -> None:
        g.request_id = uuid.uuid4().hex[:16]

    if not _stderr_handler_added:
        sh = logging.StreamHandler()
        sh.setFormatter(logging.Formatter("%(message)s"))
        _LOGGER.addHandler(sh)
        _stderr_handler_added = True

    log_path = app.config.get("SECURITY_LOG_PATH") or ""
    if isinstance(log_path, str) and log_path.strip():
        p = log_path.strip()
        if p not in _file_handler_paths:
            try:
                fh = logging.FileHandler(p, encoding="utf-8")
                fh.setFormatter(logging.Formatter("%(message)s"))
                _LOGGER.addHandler(fh)
                _file_handler_paths.add(p)
            except OSError:
                pass

    @app.errorhandler(403)
    def _log_forbidden(exc):  # type: ignore[no-untyped-def]
        try:
            emit_security_event(
                event_type="authz.access_denied",
                severity="warning",
                component="flask.error_handler",
                action="access",
                result="fail",
                description="Forbidden",
                reason_code="http_403",
                http_status=403,
            )
        except Exception:
            pass
        return exc.get_response()
