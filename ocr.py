from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from pathlib import Path
import time

# ------------ CONFIG ------------
FOLDER_PATH = r"C:\Users\Saurabh\OneDrive\Desktop\Uponly_Contact_Management"
OPEN_UPLOAD_BTN_XPATH = "/html/body/div/div/div[2]/main/div/div[2]/div[2]/div[1]/div[6]/button/span[2]"
FILE_INPUT_XPATH = "/html/body/div/div[2]/div[1]/div[2]/input"
WAIT_BETWEEN_UPLOADS = 10
# --------------------------------

def pick_all_images(folder_path):
    folder = Path(folder_path)
    exts = ("*.jpg", "*.jpeg", "*.png")
    files = []
    for ext in exts:
        files.extend(folder.glob(ext))
    return [str(f.resolve()) for f in sorted(files)]

# ✅ Chrome setup
options = webdriver.ChromeOptions()
options.add_experimental_option("detach", True)
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

driver.get("https://uponlytech.com/uponly_demo_portal/")
driver.maximize_window()
wait = WebDriverWait(driver, 15)

# --- Scroll to bring element in view ---
driver.execute_script("window.scrollTo(0, document.body.scrollHeight * 0.25);")

# --- Try clicking the first element ---
try:
    element = wait.until(EC.presence_of_element_located(
        (By.XPATH, "/html/body/div/div/div[2]/main/div/div[2]/section[2]/div/div[2]/div[8]/div[1]")
    ))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    driver.execute_script("arguments[0].click();", element)
    print("✅ Clicked section element using JS")
except Exception as e:
    print("❌ Could not click section element:", e)

# --- STEP 1: Click the upload button safely ---
try:
    button = wait.until(EC.element_to_be_clickable((By.XPATH, OPEN_UPLOAD_BTN_XPATH)))
    driver.execute_script("arguments[0].click();", button)   # JS click avoids intercept issue
    print("✅ Upload button clicked via JS")
except Exception as e:
    print("❌ Upload button click failed:", e)

# --- STEP 2: Switch to new tab ---
time.sleep(2)
all_tabs = driver.window_handles
driver.switch_to.window(all_tabs[-1])
print("🌐 Switched to new page:", driver.current_url)

# --- STEP 3: Pick images ---
images = pick_all_images(FOLDER_PATH)
if not images:
    raise RuntimeError("⚠️ No images found in the folder.")
print(f"📂 Found {len(images)} images to upload.")

# --- STEP 4: Upload loop ---
for idx, img in enumerate(images, start=1):
    try:
        file_input = wait.until(EC.presence_of_element_located((By.XPATH, FILE_INPUT_XPATH)))
        file_input.send_keys(img)
        print(f"✅ Uploaded {idx}/{len(images)}: {img}")
    except Exception as e:
        print(f"❌ Could not upload image {img}: {e}")

    if idx < len(images):
        print(f"⏳ Waiting {WAIT_BETWEEN_UPLOADS} seconds before refreshing...")
        time.sleep(WAIT_BETWEEN_UPLOADS)
        driver.refresh()
        print("🔄 Page refreshed!")

print("🎉 All images uploaded successfully!")

input("Press ENTER to close browser...")
