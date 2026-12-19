"""Pytest + Playwright + Appium UI 自动化框架。"""

from framework.app_base_page import AppBasePage
from framework.base_page import BasePage
from framework.config import base_url, load_capabilities, load_settings

__all__ = [
    "AppBasePage",
    "BasePage",
    "base_url",
    "load_capabilities",
    "load_settings",
]
