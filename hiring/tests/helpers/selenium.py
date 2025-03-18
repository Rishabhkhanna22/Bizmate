from selenium.webdriver.firefox.webdriver import WebDriver
from selenium.webdriver.firefox.options import Options


def create_web_driver(url=None, headless=False):
    """Create Selenium web driver for functional tests."""

    options = Options()
    # Don't show browser
    if headless:
        options.add_argument("-headless")

    web_driver = WebDriver(options=options)
    if url is not None:
        web_driver.get(url)

    return web_driver
