#!/usr/bin/env python3
"""验证 adb + Appium UiAutomator2 可创建会话（打开系统设置页，不依赖业务 APK）。"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from framework.app_driver import create_driver
from framework.appium_ready import appium_unavailable_reason
from framework.config import load_capabilities


def main() -> int:
    reason = appium_unavailable_reason()
    if reason:
        print(reason, file=sys.stderr)
        return 2

    server, caps = load_capabilities()
    print(f"连接 Appium: {server}")
    print(f"profile capabilities: {caps.get('appPackage')} / {caps.get('deviceName')}")
    driver = create_driver()
    try:
        package = driver.current_package
        print(f"会话成功 current_package={package}")
        return 0 if package else 1
    finally:
        driver.quit()


if __name__ == "__main__":
    raise SystemExit(main())
