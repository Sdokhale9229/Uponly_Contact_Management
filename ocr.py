from selenium import webdriver
from selenium.webdriver import ActionChains
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from pathlib import Path

# ------------ CONFIG ------------
FOLDER_PATH = r"C:\Users\Saurabh\OneDrive\Desktop\Uponly_Contact_Management"   # folder containing your images
OPEN_UPLOAD_BTN_XPATH = "/html/body/div/div/div[2]/main/div/div[2]/div[2]/div[1]/div[6]/button/span[2]"
FILE_INPUT_XPATH = "/html/body/div/div[2]/div[1]/div[2]/input"
WAIT_BETWEEN_UPLOADS = 10   # seconds between uploads
# --------------------------------

# Function to pick all images from folder
def pick_all_images(folder_path):
    folder = Path(folder_path)
    exts = ("*.jpg", "*.jpeg", "*.png")
    files = []
    for ext in exts:
        files.extend(folder.glob(ext))
    files = sorted(files)  # sort by name
    return [str(f.resolve()) for f in files]

# Keep Chrome open after script
options = webdriver.ChromeOptions()
options.add_experimental_option("detach", True)

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
driver.get("https://uponlytech.com/uponly_demo_portal/")
driver.maximize_window()

time.sleep(2)  # wait for page load

# ✅ Scroll to 40% of total page height
driver.execute_script("window.scrollTo(0, document.body.scrollHeight * 0.25);")

try:
    element = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "/html/body/div/div/div[2]/main/div/div[2]/section[2]/div/div[2]/div[8]/div[1]"))
    )

    # Scroll into view
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    time.sleep(1)

    # JS click
    driver.execute_script("arguments[0].click();", element)
    print("✅ Clicked using JavaScript!")

except Exception as e:
    print("❌ Could not click element:", e)

# Scroll back to top
driver.execute_script("window.scrollTo({top: 0, behavior: 'smooth'});")

wait = WebDriverWait(driver, 15)

# --- STEP 1: CLICK THE BUTTON TO OPEN UPLOAD PAGE ---
button = wait.until(EC.element_to_be_clickable((By.XPATH, OPEN_UPLOAD_BTN_XPATH)))
button.click()
print("✅ Button clicked!")

# --- STEP 2: SWITCH TO NEW TAB / PAGE ---
time.sleep(2)  # small delay to let new page open
all_tabs = driver.window_handles
driver.switch_to.window(all_tabs[-1])   # switch to the latest opened tab
print("🌐 Switched to new page:", driver.current_url)

# --- STEP 3: PICK ALL IMAGES ---
images = pick_all_images(FOLDER_PATH)
if not images:
    raise RuntimeError("⚠️ No images found in the folder.")

print(f"📂 Found {len(images)} images to upload.")

# --- STEP 4: LOOP THROUGH ALL IMAGES ---
for idx, img in enumerate(images, start=1):
    try:
        file_input = wait.until(EC.presence_of_element_located((By.XPATH, FILE_INPUT_XPATH)))
        file_input.send_keys(img)
        print(f"✅ Uploaded {idx}/{len(images)}: {img}")
    except Exception as e:
        print(f"❌ Could not upload image {img}: {e}")

    if idx < len(images):  # skip refresh after the last one
        print(f"⏳ Waiting {WAIT_BETWEEN_UPLOADS} seconds before refreshing...")
        time.sleep(WAIT_BETWEEN_UPLOADS)

        driver.refresh()
        print("🔄 Page refreshed!")

print("🎉 All images uploaded successfully!")

# Keep browser open
input("Press ENTER to close browser...")
