import pytest

from examples.pages.settings_page import SettingsPage

pytestmark = [pytest.mark.android, pytest.mark.smoke]


def test_open_android_settings(driver):
    settings = SettingsPage(driver)
    settings.wait_loaded()
    assert settings.is_settings_foreground()
    assert settings.has_settings_node()
