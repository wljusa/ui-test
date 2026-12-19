"""Android 系统设置页。不依赖业务 APK。"""
from __future__ import annotations

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait

from framework.app_base_page import AppBasePage

SETTINGS_PACKAGE = "com.android.settings"
_ROOT = (AppiumBy.XPATH, "//*[@package='com.android.settings']")


class SettingsPage(AppBasePage):
    def wait_loaded(self, timeout: float = 15.0) -> None:
        WebDriverWait(self.driver, timeout).until(
            lambda drv: str(getattr(drv, "current_package", "") or "") == SETTINGS_PACKAGE
        )
        self.wait_visible(_ROOT, timeout=timeout)

    def is_settings_foreground(self) -> bool:
        return self.current_package() == SETTINGS_PACKAGE

    def has_settings_node(self, timeout: float = 5.0) -> bool:
        return self.exists(_ROOT, timeout=timeout)
