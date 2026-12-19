"""探测 adb 设备与 Appium 服务。不可用时给出跳过原因，避免无设备时整场失败。"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import urllib.error
import urllib.request
from typing import List, Optional
from urllib.parse import urljoin

from framework.config import appium_server_url

STATUS_TIMEOUT_SEC = 2.0
ADB_TIMEOUT_SEC = 5.0


def list_ready_devices() -> List[str]:
    """返回 adb 状态为 device 的序列号。adb 不存在或命令失败时返回空列表。"""
    adb = shutil.which("adb")
    if not adb:
        return []
    try:
        result = subprocess.run(
            [adb, "devices"],
            capture_output=True,
            text=True,
            timeout=ADB_TIMEOUT_SEC,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return []
    devices: List[str] = []
    for line in (result.stdout or "").splitlines():
        text = line.strip()
        if not text or text.startswith("List of devices"):
            continue
        parts = text.split()
        if len(parts) >= 2 and parts[1] == "device":
            devices.append(parts[0])
    return devices


def _status_url(server: str) -> str:
    base = (server or "").strip().rstrip("/")
    if base.endswith("/wd/hub"):
        base = base[: -len("/wd/hub")]
    return urljoin(base + "/", "status")


def appium_is_up(server: Optional[str] = None) -> bool:
    """Appium /status 可访问且 ready 不为 false 时视为就绪。"""
    target = _status_url(server or appium_server_url())
    try:
        with urllib.request.urlopen(target, timeout=STATUS_TIMEOUT_SEC) as response:
            payload = json.loads(response.read().decode("utf-8") or "{}")
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError, ValueError):
        return False
    value = payload.get("value") if isinstance(payload, dict) else None
    if isinstance(value, dict) and value.get("ready") is False:
        return False
    return True


def appium_unavailable_reason(server: Optional[str] = None) -> Optional[str]:
    """环境可跑 Android 用例时返回 None，否则返回跳过原因。"""
    if shutil.which("adb") is None:
        return "未找到 adb，跳过 Android 用例"
    devices = list_ready_devices()
    wanted = os.environ.get("ANDROID_DEVICE", "").strip()
    if wanted:
        if wanted not in devices:
            return f"设备 {wanted} 未就绪，跳过 Android 用例"
    elif not devices:
        return "没有已连接的 Android 设备，跳过 Android 用例"
    target = server or appium_server_url()
    if not appium_is_up(target):
        return f"Appium 未就绪 ({target})，跳过 Android 用例"
    return None
