"""Appium capabilities 只从 yaml 和环境变量来。"""
from __future__ import annotations

from pathlib import Path

import pytest

from framework.config import load_capabilities, resolve_appium_server

SAMPLE = """
default_profile: android_settings
appium_server: http://127.0.0.1:4723
appium_use_legacy_hub: false
profiles:
  android_settings:
    platformName: Android
    deviceName: emulator-5554
    appPackage: com.android.settings
  other:
    platformName: Android
    deviceName: emulator-5556
    appPackage: com.example.app
"""


def test_load_capabilities_default_profile(tmp_path: Path, monkeypatch):
    monkeypatch.delenv("APP_PROFILE", raising=False)
    monkeypatch.delenv("ANDROID_DEVICE", raising=False)
    monkeypatch.delenv("APPIUM_SERVER_URL", raising=False)
    path = tmp_path / "capabilities.yaml"
    path.write_text(SAMPLE, encoding="utf-8")
    server, caps = load_capabilities(path=path)
    assert server == "http://127.0.0.1:4723"
    assert caps["appPackage"] == "com.android.settings"
    assert caps["deviceName"] == "emulator-5554"


def test_android_device_overrides_caps(tmp_path: Path, monkeypatch):
    path = tmp_path / "capabilities.yaml"
    path.write_text(SAMPLE, encoding="utf-8")
    monkeypatch.setenv("ANDROID_DEVICE", "R58M123")
    monkeypatch.delenv("APPIUM_SERVER_URL", raising=False)
    _server, caps = load_capabilities(path=path)
    assert caps["deviceName"] == "R58M123"
    assert caps["udid"] == "R58M123"


def test_app_profile_selects_other(tmp_path: Path, monkeypatch):
    path = tmp_path / "capabilities.yaml"
    path.write_text(SAMPLE, encoding="utf-8")
    monkeypatch.setenv("APP_PROFILE", "other")
    monkeypatch.delenv("ANDROID_DEVICE", raising=False)
    _server, caps = load_capabilities(path=path)
    assert caps["appPackage"] == "com.example.app"


def test_unknown_profile_raises(tmp_path: Path, monkeypatch):
    path = tmp_path / "capabilities.yaml"
    path.write_text(SAMPLE, encoding="utf-8")
    monkeypatch.delenv("APP_PROFILE", raising=False)
    with pytest.raises(KeyError):
        load_capabilities("missing", path=path)


def test_appium_server_url_env_overrides_yaml(tmp_path: Path, monkeypatch):
    path = tmp_path / "capabilities.yaml"
    path.write_text(SAMPLE, encoding="utf-8")
    monkeypatch.setenv("APPIUM_SERVER_URL", "http://10.0.0.8:4723")
    server, _caps = load_capabilities(path=path)
    assert server == "http://10.0.0.8:4723"


def test_legacy_hub_appends_wd_hub(monkeypatch):
    monkeypatch.delenv("APPIUM_SERVER_URL", raising=False)
    assert (
        resolve_appium_server("http://127.0.0.1:4723", legacy_hub=True)
        == "http://127.0.0.1:4723/wd/hub"
    )
