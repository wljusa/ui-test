"""失败截图同时识别 Playwright Page 与 Appium driver。"""
from __future__ import annotations

from pathlib import Path

from framework.screenshots import (
    _is_appium_driver,
    _is_playwright_page,
    _page_is_open,
    _take_page_screenshot,
    screenshot_label,
)


class _FakePage:
    url = "https://demo.playwright.dev/todomvc"

    def is_closed(self) -> bool:
        return False

    def screenshot(self, **_kwargs) -> None:
        return None


class _FakeDriver:
    session_id = "session-1"
    current_package = "com.android.settings"

    def get_screenshot_as_png(self) -> bytes:
        return b"png-bytes"


class _ClosedDriver:
    session_id = None
    current_package = "com.android.settings"

    def get_screenshot_as_png(self) -> bytes:
        return b""


def test_detect_playwright_page_and_appium_driver():
    page = _FakePage()
    driver = _FakeDriver()
    assert _is_playwright_page(page)
    assert not _is_appium_driver(page)
    assert _is_appium_driver(driver)
    assert not _is_playwright_page(driver)
    assert _page_is_open(page)
    assert _page_is_open(driver)
    assert not _page_is_open(_ClosedDriver())


def test_appium_screenshot_writes_png(tmp_path: Path):
    path = tmp_path / "device.png"
    assert _take_page_screenshot(_FakeDriver(), str(path))
    assert path.read_bytes() == b"png-bytes"


def test_appium_label_uses_package():
    assert screenshot_label(_FakeDriver()) == "com_android_settings"
