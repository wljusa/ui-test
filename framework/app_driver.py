"""Appium 会话工厂：合并 profile 与环境变量，创建失败时重试。"""
from __future__ import annotations

import time
from typing import Any, Dict, Optional, Tuple

from appium import webdriver
from appium.options.common import AppiumOptions

from framework.config import load_capabilities

CREATE_ATTEMPTS = 3
CREATE_RETRY_DELAY_SEC = 0.8


def build_capabilities(
    profile: Optional[str] = None,
    extra_caps: Optional[Dict[str, Any]] = None,
) -> Tuple[str, Dict[str, Any]]:
    server, caps = load_capabilities(profile)
    if extra_caps:
        caps = dict(caps)
        caps.update(extra_caps)
    return server, caps


def create_driver(
    profile: Optional[str] = None,
    extra_caps: Optional[Dict[str, Any]] = None,
    *,
    attempts: int = CREATE_ATTEMPTS,
    retry_delay_sec: float = CREATE_RETRY_DELAY_SEC,
) -> webdriver.Remote:
    """创建 Appium 会话。关闭隐式等待，超时交给页面对象的显式等待。"""
    server, caps = build_capabilities(profile=profile, extra_caps=extra_caps)
    last_error: Optional[BaseException] = None
    total = max(1, int(attempts))
    for attempt in range(1, total + 1):
        driver = None
        try:
            options = AppiumOptions()
            options.load_capabilities(caps)
            driver = webdriver.Remote(command_executor=server, options=options)
            driver.implicitly_wait(0)
            package = caps.get("appPackage")
            if isinstance(package, str) and package.strip():
                try:
                    driver.activate_app(package.strip())
                except Exception as exc:
                    print(f"\n[WARN] activate_app 跳过: {exc}")
            try:
                driver.update_settings({"waitForIdleTimeout": 0})
            except Exception:
                pass
            return driver
        except Exception as exc:
            last_error = exc
            if driver is not None:
                try:
                    driver.quit()
                except Exception:
                    pass
            print(
                f"\n[WARN] Appium 会话创建失败 ({attempt}/{total}): "
                f"{type(exc).__name__}: {exc}"
            )
            if attempt < total:
                time.sleep(retry_delay_sec * attempt)
    assert last_error is not None
    raise last_error
