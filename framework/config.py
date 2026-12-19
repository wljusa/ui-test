"""按 --env / TEST_ENV 读取配置。地址和账号只来自 yaml 或环境变量。"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import yaml

ROOT = Path(__file__).resolve().parents[1]
ENVIRONMENTS = ("test", "prod")
_LEGACY_HUB_SUFFIX = "/wd/hub"


def resolve_env_name(explicit: Optional[str] = None) -> str:
    """优先显式参数，其次 TEST_ENV，默认 test。"""
    name = (explicit or os.environ.get("TEST_ENV") or "test").strip().lower()
    if name not in ENVIRONMENTS:
        raise ValueError("TEST_ENV/--env 仅支持 test 或 prod")
    return name


def settings_path() -> Path:
    """本地 settings.yaml 优先；没有则用仓库里的示例。"""
    local = ROOT / "config" / "settings.yaml"
    if local.is_file():
        return local
    return ROOT / "config" / "settings.example.yaml"


def load_settings(
    env: Optional[str] = None, path: Optional[Path] = None
) -> Dict[str, Any]:
    """返回当前环境配置。BASE_URL 环境变量覆盖 yaml 里的 base_url。"""
    env_name = resolve_env_name(env)
    source = Path(path) if path is not None else settings_path()
    raw = yaml.safe_load(source.read_text(encoding="utf-8")) or {}
    block = dict(raw.get(env_name) or {})
    override = os.environ.get("BASE_URL", "").strip()
    if override:
        block["base_url"] = override
    block.setdefault("base_url", "")
    return block


def base_url(env: Optional[str] = None) -> str:
    return str(load_settings(env).get("base_url") or "").rstrip("/")


def capabilities_path() -> Path:
    """本地 capabilities.yaml 优先；没有则用仓库里的示例。"""
    local = ROOT / "config" / "capabilities.yaml"
    if local.is_file():
        return local
    return ROOT / "config" / "capabilities.example.yaml"


def _legacy_hub_enabled(raw: Dict[str, Any]) -> bool:
    env = os.environ.get("APPIUM_USE_LEGACY_HUB", "").strip().lower()
    if env in ("1", "true", "yes"):
        return True
    if env in ("0", "false", "no"):
        return False
    return bool(raw.get("appium_use_legacy_hub", False))


def resolve_appium_server(raw_server: str, *, legacy_hub: bool = False) -> str:
    """APPIUM_SERVER_URL 视为最终地址；否则按配置决定是否补 /wd/hub。"""
    override = os.environ.get("APPIUM_SERVER_URL", "").strip()
    server = (override or raw_server or "http://127.0.0.1:4723").strip().rstrip("/")
    if override:
        return server
    if legacy_hub and not server.endswith(_LEGACY_HUB_SUFFIX):
        return server + _LEGACY_HUB_SUFFIX
    return server


def load_capabilities(
    profile: Optional[str] = None, path: Optional[Path] = None
) -> Tuple[str, Dict[str, Any]]:
    """返回 (Appium 地址, 当前 profile 能力)。ANDROID_DEVICE 覆盖 deviceName 与 udid。"""
    source = Path(path) if path is not None else capabilities_path()
    raw = yaml.safe_load(source.read_text(encoding="utf-8")) or {}
    profiles = dict(raw.get("profiles") or {})
    name = (
        (profile or "").strip()
        or os.environ.get("APP_PROFILE", "").strip()
        or str(raw.get("default_profile") or "").strip()
    )
    if not name:
        raise KeyError("capabilities 未指定 default_profile 或 APP_PROFILE")
    if name not in profiles:
        raise KeyError(f"capabilities 中未找到 profile: {name}，可选: {list(profiles)}")
    caps = dict(profiles[name] or {})
    device = os.environ.get("ANDROID_DEVICE", "").strip()
    if device:
        caps["deviceName"] = device
        caps["udid"] = device
    server = resolve_appium_server(
        str(raw.get("appium_server") or "http://127.0.0.1:4723"),
        legacy_hub=_legacy_hub_enabled(raw),
    )
    return server, caps


def appium_server_url(path: Optional[Path] = None) -> str:
    server, _caps = load_capabilities(path=path)
    return server
