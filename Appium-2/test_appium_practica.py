# ============================================================
#  PRACTICA DE AUTOMATIZACION CON APPIUM
#  App      : Configuracion de Android (Settings)
#  Uso      : python test_appium_practica.py
#
#  PASOS PREVIOS:
#    1. Iniciar el emulador en Android Studio
#    2. En una terminal aparte ejecutar: appium
#    3. En otra terminal ejecutar:       python test_appium_practica.py
# ============================================================

from appium import webdriver
from appium.options.android import UiAutomator2Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

# ─────────────────────────────────────────────────────────────
# CONFIGURACION
# ─────────────────────────────────────────────────────────────

options = UiAutomator2Options()
options.platform_name   = "Android"
options.device_name     = "Android Emulator"
options.automation_name = "UiAutomator2"
options.no_reset        = True
options.app_package     = "com.android.settings"
options.app_activity    = "com.android.settings.Settings"

ESPERA = 10

# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────

def screenshot(driver, nombre):
    carpeta = "screenshots"
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, f"{nombre}_{int(time.time())}.png")
    driver.save_screenshot(ruta)
    print(f"  [Screenshot] {ruta}")

def scroll_abajo(driver):
    size = driver.get_window_size()
    cx   = size["width"] // 2
    h    = size["height"]
    driver.swipe(cx, int(h * 0.75), cx, int(h * 0.25), duration=600)
    time.sleep(0.5)

def scroll_arriba(driver):
    size = driver.get_window_size()
    cx   = size["width"] // 2
    h    = size["height"]
    driver.swipe(cx, int(h * 0.25), cx, int(h * 0.75), duration=600)
    time.sleep(0.5)

def abrir_settings(driver):
    """Lanza la app Settings directamente sin importar donde este el emulador."""
    driver.activate_app("com.android.settings")
    time.sleep(2)

def ir_al_inicio_de_lista(driver):
    """Hace scroll al tope de la lista para partir siempre desde arriba."""
    for _ in range(5):
        scroll_arriba(driver)

def buscar_texto_en_pantalla(driver, palabras):
    """Busca un elemento que contenga alguna de las palabras dadas."""
    elementos = driver.find_elements(By.CLASS_NAME, "android.widget.TextView")
    for e in elementos:
        texto = e.text.strip()
        if any(p.lower() in texto.lower() for p in palabras):
            return e
    return None

def buscar_con_scroll(driver, palabras, max_scrolls=6):
    """Busca un elemento haciendo scroll si no esta visible."""
    ir_al_inicio_de_lista(driver)
    for _ in range(max_scrolls):
        elemento = buscar_texto_en_pantalla(driver, palabras)
        if elemento:
            return elemento
        scroll_abajo(driver)
    return None

def separador(titulo):
    print("\n" + "=" * 55)
    print(f"  {titulo}")
    print("=" * 55)

resultados = []

def registrar(nombre, estado, detalle=""):
    resultados.append((nombre, estado, detalle))
    icono = "PASS" if estado == "PASS" else "FAIL"
    print(f"  [{icono}] {nombre}" + (f" — {detalle}" if detalle else ""))

# ─────────────────────────────────────────────────────────────
# CONEXION
# ─────────────────────────────────────────────────────────────

print("\nConectando con Appium...")
driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
driver.implicitly_wait(ESPERA)
time.sleep(3)
print("Conexion exitosa.")

# ─────────────────────────────────────────────────────────────
# TC-01: Pantalla principal de Settings carga correctamente
# ─────────────────────────────────────────────────────────────
separador("TC-01: Pantalla principal de Settings")

try:
    abrir_settings(driver)
    ir_al_inicio_de_lista(driver)

    elementos = driver.find_elements(By.CLASS_NAME, "android.widget.TextView")
    textos = [e.text for e in elementos if e.text.strip() != ""]

    print("  Opciones visibles en Settings:")
    for t in textos:
        print(f"    - {t}")

    screenshot(driver, "TC01_pantalla_principal")
    assert len(textos) > 0, "No se encontraron opciones en Settings"
    registrar("TC-01: Pantalla principal visible", "PASS", f"{len(textos)} opciones encontradas")

except Exception as e:
    screenshot(driver, "TC01_fallo")
    registrar("TC-01: Pantalla principal visible", "FAIL", str(e)[:80])

time.sleep(1)

# ─────────────────────────────────────────────────────────────
# TC-02: Busqueda interna — WiFi y Bluetooth
# ─────────────────────────────────────────────────────────────
separador("TC-02: Busqueda interna")

try:
    abrir_settings(driver)
    ir_al_inicio_de_lista(driver)

    # Tocar la barra de busqueda usando el resource-id conocido
    barra = driver.find_element(
        By.XPATH,
        '//*[@resource-id="com.android.settings:id/search_bar"'
        ' or @content-desc="Search settings"]'
    )
    barra.click()
    time.sleep(1)

    # Campo de texto del buscador
    campo = driver.find_element(
        By.XPATH,
        '//*[@resource-id="com.android.settings:id/search_src_text"'
        ' or @class="android.widget.EditText"]'
    )

    # --- Buscar WiFi ---
    campo.clear()
    campo.send_keys("WiFi")
    time.sleep(1.5)
    screenshot(driver, "TC02_busqueda_wifi")

    elementos = driver.find_elements(By.CLASS_NAME, "android.widget.TextView")
    textos_wifi = [e.text for e in elementos if "wi-fi" in e.text.lower() or "wifi" in e.text.lower()]
    print(f"  Resultados WiFi: {textos_wifi}")
    assert len(textos_wifi) > 0, "No aparecio resultado para WiFi"
    registrar("TC-02a: Busqueda WiFi", "PASS", textos_wifi[0])

    # --- Buscar Bluetooth ---
    campo.clear()
    campo.send_keys("Bluetooth")
    time.sleep(1.5)
    screenshot(driver, "TC02_busqueda_bluetooth")

    elementos = driver.find_elements(By.CLASS_NAME, "android.widget.TextView")
    textos_bt = [e.text for e in elementos if "bluetooth" in e.text.lower()]
    print(f"  Resultados Bluetooth: {textos_bt}")
    assert len(textos_bt) > 0, "No aparecio resultado para Bluetooth"
    registrar("TC-02b: Busqueda Bluetooth", "PASS", textos_bt[0])

except Exception as e:
    screenshot(driver, "TC02_fallo")
    registrar("TC-02: Busqueda interna", "FAIL", str(e)[:80])

driver.back()
time.sleep(1)

# ─────────────────────────────────────────────────────────────
# TC-03: Navegar a Red e Internet
# ─────────────────────────────────────────────────────────────
separador("TC-03: Navegar a Red e Internet")

try:
    abrir_settings(driver)

    opcion_red = buscar_con_scroll(
        driver,
        ["Network", "Internet", "Red", "Connections", "Network & internet"]
    )
    assert opcion_red is not None, "No se encontro la opcion de Red"

    print(f"  Opcion encontrada: {opcion_red.text}")
    screenshot(driver, "TC03_opcion_red")
    opcion_red.click()
    time.sleep(2)

    # Listar contenido de la seccion
    elementos = driver.find_elements(By.CLASS_NAME, "android.widget.TextView")
    textos = [e.text for e in elementos if e.text.strip() != ""]
    print("  Contenido de Red e Internet:")
    for t in textos:
        print(f"    - {t}")

    screenshot(driver, "TC03_seccion_red")
    assert len(textos) > 0, "La seccion no mostro contenido"
    registrar("TC-03: Navegar a Red e Internet", "PASS", f"{len(textos)} elementos visibles")

    # Volver
    driver.back()
    time.sleep(1)
    screenshot(driver, "TC03_regreso")
    registrar("TC-03b: Volver desde Red", "PASS")

except Exception as e:
    screenshot(driver, "TC03_fallo")
    registrar("TC-03: Navegar a Red e Internet", "FAIL", str(e)[:80])

time.sleep(1)

# ─────────────────────────────────────────────────────────────
# TC-04: Scroll en la lista principal
# ─────────────────────────────────────────────────────────────
separador("TC-04: Scroll en pantalla principal")

try:
    abrir_settings(driver)
    ir_al_inicio_de_lista(driver)
    screenshot(driver, "TC04_inicio")

    # Scroll hacia abajo 3 veces
    for i in range(3):
        scroll_abajo(driver)
        print(f"  Scroll abajo #{i+1}")

    elementos = driver.find_elements(By.CLASS_NAME, "android.widget.TextView")
    textos = [e.text for e in elementos if e.text.strip() != ""]
    print("  Opciones visibles tras scroll abajo:")
    for t in textos:
        print(f"    - {t}")

    screenshot(driver, "TC04_scroll_abajo")

    # Scroll hacia arriba 3 veces
    for i in range(3):
        scroll_arriba(driver)
        print(f"  Scroll arriba #{i+1}")

    screenshot(driver, "TC04_scroll_arriba")
    assert len(textos) > 0, "No se encontraron elementos tras el scroll"
    registrar("TC-04: Scroll vertical", "PASS", f"{len(textos)} elementos visibles")

except Exception as e:
    screenshot(driver, "TC04_fallo")
    registrar("TC-04: Scroll vertical", "FAIL", str(e)[:80])

time.sleep(1)

# ─────────────────────────────────────────────────────────────
# TC-05: Navegar a Acerca del telefono
# ─────────────────────────────────────────────────────────────
separador("TC-05: Acerca del telefono (About phone)")

try:
    abrir_settings(driver)

    opcion_about = buscar_con_scroll(
        driver,
        ["About phone", "About emulated", "About device", "Acerca del telefono", "Acerca"]
    )
    assert opcion_about is not None, "No se encontro la opcion About phone"

    print(f"  Opcion encontrada: {opcion_about.text}")
    screenshot(driver, "TC05_about_encontrado")
    opcion_about.click()
    time.sleep(2)

    # Listar informacion del dispositivo
    elementos = driver.find_elements(By.CLASS_NAME, "android.widget.TextView")
    textos = [e.text for e in elementos if e.text.strip() != ""]
    print("  Informacion del dispositivo:")
    for t in textos:
        print(f"    - {t}")

    screenshot(driver, "TC05_about_abierto")
    assert len(textos) > 0, "No se mostro informacion del dispositivo"
    registrar("TC-05: Acerca del telefono", "PASS", f"{len(textos)} datos encontrados")

    # Volver
    driver.back()
    time.sleep(1)
    screenshot(driver, "TC05_regreso")
    registrar("TC-05b: Volver desde About", "PASS")

except Exception as e:
    screenshot(driver, "TC05_fallo")
    registrar("TC-05: Acerca del telefono", "FAIL", str(e)[:80])

# ─────────────────────────────────────────────────────────────
# RESUMEN FINAL
# ─────────────────────────────────────────────────────────────
separador("RESUMEN DE RESULTADOS")

total  = len(resultados)
passed = sum(1 for _, e, _ in resultados if e == "PASS")
failed = total - passed

for nombre, estado, detalle in resultados:
    icono = "OK" if estado == "PASS" else "XX"
    linea = f"  [{icono}] {nombre}"
    if detalle:
        linea += f" — {detalle}"
    print(linea)

print(f"\n  Total: {total} | PASS: {passed} | FAIL: {failed}")
print(f"  Screenshots en: screenshots/")
print("=" * 55)

# ─────────────────────────────────────────────────────────────
# CERRAR
# ─────────────────────────────────────────────────────────────
time.sleep(2)
driver.quit()
print("\nSesion cerrada correctamente.")