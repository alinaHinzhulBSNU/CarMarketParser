import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium_stealth import stealth
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


# НАЛАШТОВАНО ДЛЯ УНИКНЕННЯ БЛОКУВАННЯ
def setup_driver():

    # OPTIONS
    options = webdriver.ChromeOptions()

    options.add_argument("--lang=uk-UA,uk")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument(f"--window-size={random.randint(1600, 1920)},{random.randint(600, 960)}")

    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    # ВИМИКАЄМО ЗОБРАЖЕННЯ
    prefs = {
        "profile.managed_default_content_settings.images": 2
    }
    options.add_experimental_option("prefs", prefs)

    # DRIVER
    driver = webdriver.Chrome(options=options)

    stealth(driver,
            languages=["uk-UA", "uk"],
            vendor="Google Inc.",
            platform="Win32",
            webgl_vendor="Intel Inc.",
            renderer="Intel Iris Xe Graphics",
            fix_hairline=True,
        )
    
    # TIME ZONE
    driver.execute_cdp_cmd("Emulation.setTimezoneOverride", {"timezoneId": "Europe/Kyiv"})
    
    driver.execute_script("""
        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        Object.defineProperty(navigator, 'hardwareConcurrency', {get: () => 8});
        Object.defineProperty(navigator, 'deviceMemory', {get: () => 8});
    """)

    return driver


# WEB SCRAPING
def stealth_data_load(driver, URL):
    try:
        driver.get(URL)
        time.sleep(random.randint(1, 2)) # like human

        # чекаємо, що з’являться хоч якісь img
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "img"))
        )

        # беремо тільки потрібні (і не змушуємо чекати "всі")
        imgs = [i for i in driver.find_elements(By.CSS_SELECTOR, "img") if (i.get_attribute("src") or "").startswith(
            "https://images2.exist.ua/media/images/products/"
        )]

        records = []
        for element_web in imgs:
            try:
                attributes_dict = driver.execute_script(
                    """
                    var items = {};
                    for (var i = 0; i < arguments[0].attributes.length; i++) {
                        items[arguments[0].attributes[i].name] =
                        arguments[0].attributes[i].value;
                    }
                    return items;
                    """,
                    element_web
                )
                attributes_dict["text"] = element_web.text
                records.append(attributes_dict)
            except:
                pass
        
        return records
    except:
        return None
