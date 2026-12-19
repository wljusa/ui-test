Pytest + Playwright + Appium UI automation framework: page objects, multi-env config, failure screenshots, and loading-mask click recovery.

# ui-test

从多端 UI 自动化项目里抽出的 Pytest 框架。浏览器用 Playwright，Android 原生界面用 Appium。仓库只保留可复用的运行能力，并附不需要账号的示例。

## 能做什么

- 用 `--env=test|prod` 切换环境，`base_url` 来自配置文件，可用 `BASE_URL` 覆盖
- Web Page Object 基类：打开页面、按按钮或文案点击、按标签填写、等待弹窗、读取表头
- Android Page Object 基类：显式等待、点击、输入、判断节点是否存在
- 浏览器默认动作超时 15 秒、导航超时 30 秒；Chromium 启动失败会重试
- Appium 会话关闭隐式等待，创建失败会重试；没有设备或 Appium 未启动时跳过 Android 用例
- 全屏 loading 挡住点击时先短等，仍不消失就摘掉遮罩再点，避免空等到超时
- Web 与 Android 用例失败或跳过时截图，挂到 Allure
- 会话结束打印登录耗时、用例耗时和墙钟时间；单条用例超过 20 秒只打标记

## 目录

```
framework/          配置、浏览器、Appium 会话、页面基类、点击守卫、截图、耗时
conftest.py         pytest 夹具与钩子
config/             settings.example.yaml、capabilities.example.yaml
examples/tests      TodoMVC 示例，以及本地 loading 遮罩示例
examples/app        Android 系统设置页示例
scripts/            Appium 会话探测
tests/unit/         不打开浏览器、不连设备的单元测试
```

## 安装

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
```

Android 示例还需要本机 Android SDK、已连接的模拟器或真机，以及 Appium 2 与 UiAutomator2：

```bash
npx appium driver install uiautomator2
npx appium --port 4723
adb devices
```

把 `config/capabilities.example.yaml` 复制为 `config/capabilities.yaml` 后，可改设备名和 Appium 地址。`APPIUM_SERVER_URL`、`ANDROID_DEVICE`、`APP_PROFILE` 会覆盖 yaml。

## 运行

```bash
pytest tests/unit
pytest examples/tests --env=test
pytest examples/app --env=test
pytest --env=test
```

没有设备或 Appium 时，`examples/app` 会跳过，Web 与单元测试仍会执行。本地想看浏览器时加 `HEADED=1`。已有登录态时把 Playwright `storage_state` 的路径赋给 `STORAGE_STATE`，上下文会自动带上。

单独探测 Appium 与系统设置页会话：

```bash
python scripts/verify_appium_android.py
```

## 持续集成

工作流在 [`ci/ui.yml`](ci/ui.yml)。复制到 `.github/workflows/ui.yml` 后，推送到 GitHub 会安装 Chromium 并执行单元测试和 Playwright 示例。GitHub 托管环境不启动模拟器，Android 示例留在本机或自备设备上跑。当前账号的命令行令牌没有 `workflow` 权限时，GitHub 会拒绝直接提交 `.github/workflows` 下的文件。

## 换成自己的项目

1. 复制 `config/settings.example.yaml` 为 `config/settings.yaml`，复制 `config/capabilities.example.yaml` 为 `config/capabilities.yaml`（这两个文件已在 `.gitignore` 中）。
2. 为 `test` 和 `prod` 分别填写 `base_url`。Android 填写自己的 `appPackage` / `appActivity`。账号、密码、token 用环境变量传入，不要写进仓库。
3. 浏览器页面继承 `framework.base_page.BasePage`，用例夹具名是 `page`。Android 页面继承 `framework.app_base_page.AppBasePage`，用例夹具名是 `driver`。

```python
from framework.base_page import BasePage
from framework.config import base_url

class LoginPage(BasePage):
    def open_login(self) -> None:
        self.open("/login")

def test_open_login(page):
    LoginPage(page, base_url()).open_login()
```

```python
from appium.webdriver.common.appiumby import AppiumBy
from framework.app_base_page import AppBasePage

class HomePage(AppBasePage):
    TITLE = (AppiumBy.ID, "com.example.app:id/title")

    def title_text(self) -> str:
        return self.get_text(self.TITLE)

def test_home_title(driver):
    assert HomePage(driver).title_text()
```
