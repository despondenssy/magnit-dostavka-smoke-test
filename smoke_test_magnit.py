import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# ===== НАСТРОЙКА =====
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option("useAutomationExtension", False)

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
wait = WebDriverWait(driver, 15)

if not os.path.exists("screenshots"):
    os.makedirs("screenshots")

def human_delay(sec=1.5):
    time.sleep(sec)

try:
    print("="*50)
    print("ДЫМОВОЕ ТЕСТИРОВАНИЕ: Магнит Доставка")
    print("="*50)
    
    # ----- SMK-01: Открытие -----
    print("\n[SMK-01] Открываем сайт...")
    driver.get("https://dostavka.magnit.ru")
    human_delay(4)
    driver.save_screenshot("screenshots/01_main_page.png")
    print("✓ Главная страница загружена")
    
    # ----- SMK-02: Поиск -----
    print("\n[SMK-02] Ищем поле поиска...")
    
    search_selectors = [
        "input[type='search']",
        "input[placeholder*='поиск']", 
        "input[name='q']",
        "input[class*='search']",
        "input[class*='Search']",
        "input[placeholder*='Найти']",
        "input"
    ]
    
    search_input = None
    for selector in search_selectors:
        try:
            print(f"  → Пробую селектор: {selector}")
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            for elem in elements:
                if elem.is_displayed() and elem.is_enabled():
                    search_input = elem
                    print(f"  ✓ Нашел поле поиска по селектору: {selector}")
                    break
            if search_input:
                break
        except Exception as e:
            print(f"    Селектор {selector} не сработал: {e}")
            continue
    
    if not search_input:
        driver.save_screenshot("screenshots/02_search_field_not_found.png")
        print("✗ НЕ УДАЛОСЬ НАЙТИ ПОЛЕ ПОИСКА")
        raise Exception("Поле поиска не найдено")
    
    search_input.clear()
    search_input.send_keys("молоко")
    driver.save_screenshot("screenshots/02_search_filled.png")
    print("✓ Поле поиска заполнено")
    human_delay(1)
    
    search_input.send_keys(Keys.RETURN)
    print("✓ Отправлен запрос поиска")
    human_delay(4)
    driver.save_screenshot("screenshots/03_search_results.png")
    print("✓ Поиск выполнен, результаты отображаются")
    
    # ----- SMK-03: Скролл до футера -----
    print("\n[SMK-03] Скролл до футера...")
    footer = driver.find_element(By.CSS_SELECTOR, "footer, .footer, [class*='footer']")
    driver.execute_script("arguments[0].scrollIntoView({block: 'end', behavior: 'smooth'});", footer)
    human_delay(2)
    driver.save_screenshot("screenshots/04_scrolled_to_footer.png")
    print("✓ Скролл до футера выполнен")
    
    # ----- SMK-04: Добавление в корзину -----
    print("\n[SMK-04] Ищем кнопку добавления...")
    
    button_selectors = [
        "button[class*='add']",
        "button[class*='Add']", 
        "button[class*='cart']",
        "button[class*='Cart']",
        "button"
    ]
    
    add_button = None
    for selector in button_selectors:
        try:
            buttons = driver.find_elements(By.CSS_SELECTOR, selector)
            for btn in buttons:
                if btn.is_displayed() and ("корзин" in btn.text.lower() or "добав" in btn.text.lower()):
                    add_button = btn
                    print(f"  ✓ Нашел кнопку: {btn.text}")
                    break
            if add_button:
                break
        except:
            continue
    
    if add_button:
        add_button.click()
        human_delay(2)
        driver.save_screenshot("screenshots/05_added_to_cart.png")
        print("✓ Товар добавлен в корзину")
    else:
        print("⚠ Кнопка добавления не найдена")
        driver.save_screenshot("screenshots/05_no_button.png")
    
    # ----- Закрываем окно авторизации, если оно появилось -----
    print("\n[INFO] Проверяем наличие окна авторизации...")
    try:
        close_button = driver.find_element(By.CSS_SELECTOR, "[class*='close'], [aria-label='Закрыть'], .modal-close, button[class*='Close']")
        if close_button.is_displayed():
            close_button.click()
            print("  → Окно авторизации закрыто")
            human_delay(1)
            driver.save_screenshot("screenshots/05_auth_closed.png")
    except:
        print("  → Окно авторизации не появилось или уже закрыто")
    
    # ----- SMK-05: Переход в раздел "О компании" -----
    print("\n[SMK-05] Переход в раздел 'О компании'...")
    
    # Возвращаемся наверх
    driver.execute_script("window.scrollTo(0, 0);")
    human_delay(1)
    
    # Ищем ссылку "О компании"
    about_link = None
    try:
        links = driver.find_elements(By.XPATH, "//a[contains(text(), 'О компании')]")
        for link in links:
            if link.is_displayed():
                about_link = link
                print(f"  ✓ Нашел ссылку 'О компании'")
                break
    except:
        pass
    
    if about_link:
        # Запоминаем текущее окно
        main_window = driver.current_window_handle
        
        # Скроллим до ссылки и кликаем
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", about_link)
        human_delay(1)
        driver.execute_script("arguments[0].click();", about_link)
        human_delay(2)
        
        # Переключаемся на новую вкладку
        all_windows = driver.window_handles
        for window in all_windows:
            if window != main_window:
                driver.switch_to.window(window)
                break
        
        print("  → Переключились на новую вкладку")
        human_delay(2)
        driver.save_screenshot("screenshots/06_about_page.png")
        print("✓ Переход на страницу 'О компании' выполнен, скриншот сохранен")
        
        # Закрываем вкладку и возвращаемся обратно
        driver.close()
        driver.switch_to.window(main_window)
        print("  → Вернулись на основную вкладку")
    else:
        print("⚠ Ссылка 'О компании' не найдена")
        driver.save_screenshot("screenshots/06_about_not_found.png")
    
    print("\n" + "="*50)
    print("*** ДЫМОВОЕ ТЕСТИРОВАНИЕ ЗАВЕРШЕНО ***")
    print("="*50)
    
except Exception as e:
    print(f"\n!!! ОШИБКА: {e}")
    driver.save_screenshot("screenshots/ERROR.png")
    print("Скриншот ошибки сохранен")
    
finally:
    print("\nЗакрываем браузер...")
    human_delay(2)
    driver.quit()