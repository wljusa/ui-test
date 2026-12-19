"""无 adb、无设备或 Appium 未启动时给出跳过原因。"""
from __future__ import annotations

from framework.appium_ready import appium_unavailable_reason, list_ready_devices


def test_list_ready_devices_without_adb(monkeypatch):
    monkeypatch.setattr("framework.appium_ready.shutil.which", lambda _name: None)
    assert list_ready_devices() == []


def test_skip_when_adb_missing(monkeypatch):
    monkeypatch.setattr("framework.appium_ready.shutil.which", lambda _name: None)
    reason = appium_unavailable_reason("http://127.0.0.1:4723")
    assert reason is not None
    assert "adb" in reason


def test_skip_when_no_device(monkeypatch):
    monkeypatch.setattr("framework.appium_ready.shutil.which", lambda _name: "/usr/bin/adb")
    monkeypatch.setattr("framework.appium_ready.list_ready_devices", lambda: [])
    monkeypatch.delenv("ANDROID_DEVICE", raising=False)
    reason = appium_unavailable_reason("http://127.0.0.1:4723")
    assert reason is not None
    assert "没有已连接" in reason


def test_skip_when_named_device_missing(monkeypatch):
    monkeypatch.setattr("framework.appium_ready.shutil.which", lambda _name: "/usr/bin/adb")
    monkeypatch.setattr(
        "framework.appium_ready.list_ready_devices", lambda: ["emulator-5554"]
    )
    monkeypatch.setenv("ANDROID_DEVICE", "R58M123")
    reason = appium_unavailable_reason("http://127.0.0.1:4723")
    assert reason is not None
    assert "R58M123" in reason


def test_skip_when_appium_down(monkeypatch):
    monkeypatch.setattr("framework.appium_ready.shutil.which", lambda _name: "/usr/bin/adb")
    monkeypatch.setattr(
        "framework.appium_ready.list_ready_devices", lambda: ["emulator-5554"]
    )
    monkeypatch.delenv("ANDROID_DEVICE", raising=False)
    monkeypatch.setattr("framework.appium_ready.appium_is_up", lambda _server=None: False)
    reason = appium_unavailable_reason("http://127.0.0.1:4723")
    assert reason is not None
    assert "Appium 未就绪" in reason


def test_ready_when_device_and_appium_up(monkeypatch):
    monkeypatch.setattr("framework.appium_ready.shutil.which", lambda _name: "/usr/bin/adb")
    monkeypatch.setattr(
        "framework.appium_ready.list_ready_devices", lambda: ["emulator-5554"]
    )
    monkeypatch.delenv("ANDROID_DEVICE", raising=False)
    monkeypatch.setattr("framework.appium_ready.appium_is_up", lambda _server=None: True)
    assert appium_unavailable_reason("http://127.0.0.1:4723") is None
