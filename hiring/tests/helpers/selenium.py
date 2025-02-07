from selenium.webdriver.firefox.webdriver import WebDriver
from selenium.webdriver.firefox.options import Options


def create_web_driver(url=None):
    """Create Selenium web driver for functional tests."""
    options = Options()
    options.add_argument("-headless") # Don't show browser
    web_driver = WebDriver(options=options)
    if url is not None:
        web_driver.get(url)
    return web_driver
