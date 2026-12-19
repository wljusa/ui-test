"""Appium 原生页基类：显式等待、点击、输入和存在判断。"""
from __future__ import annotations

from typing import Tuple

from appium.webdriver.webdriver import WebDriver
from appium.webdriver.webelement import WebElement
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

Locator = Tuple[str, str]


class AppBasePage:
    def __init__(self, driver: WebDriver) -> None:
        self.driver = driver

    def find(self, locator: Locator, timeout: float = 10.0) -> WebElement:
        by, value = locator
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )

    def wait_visible(self, locator: Locator, timeout: float = 10.0) -> WebElement:
        by, value = locator
        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located((by, value))
        )

    def wait_invisible(self, locator: Locator, timeout: float = 10.0) -> None:
        by, value = locator
        WebDriverWait(self.driver, timeout).until(
            EC.invisibility_of_element_located((by, value))
        )

    def exists(self, locator: Locator, timeout: float = 3.0) -> bool:
        try:
            self.find(locator, timeout=timeout)
            return True
        except TimeoutException:
            return False

    def click(self, locator: Locator, timeout: float = 10.0) -> None:
        by, value = locator
        element = WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable((by, value))
        )
        element.click()

    def send_keys(self, locator: Locator, text: str, timeout: float = 10.0) -> None:
        element = self.find(locator, timeout=timeout)
        element.clear()
        element.send_keys(text)

    def get_text(self, locator: Locator, timeout: float = 10.0) -> str:
        element = self.wait_visible(locator, timeout=timeout)
        return element.text or ""

    def current_package(self) -> str:
        return str(getattr(self.driver, "current_package", "") or "")
