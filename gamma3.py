from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
from bs4 import BeautifulSoup

# -------------------------------------------------------------
# 1) LANCER SELENIUM
# -------------------------------------------------------------
options = webdriver.ChromeOptions()
options.add_argument("--disable-notifications")
driver = webdriver.Chrome(options=options)

url = "https://www.facebook.com/reel/841420154954101"
driver.get(url)

print("\n🔵 Connecte-toi si nécessaire…")
time.sleep(12)  # attendre login + rendu JS

# -------------------------------------------------------------
# 2) EXTRAIRE STATISTIQUES REEL
# -------------------------------------------------------------
soup = BeautifulSoup(driver.page_source, "html.parser")

labels = ["J'aimes", "Commentaires", "Partages"]
i = 0
print("\n===============================")
print("📊 STATISTIQUES")
print("===============================\n")
for span in soup.find_all("span"):
    txt = span.get_text(strip=True)
    if len(span.find_all()) == 0 and txt.replace(',', '').isdigit():
        if i < len(labels):
            print(f"{labels[i]} : {txt}")
        i += 1

# Extraire description / légende
try:
    description = soup.find("div", {"data-ad-preview": "message"}).get_text(strip=True)
    print(f"\n📝 Description du Reel : {description}")
except:
    print("\n📝 Description du Reel : introuvable")

# -------------------------------------------------------------
# 3) SCROLL POUR CHARGER LES COMMENTAIRES
# -------------------------------------------------------------
print("\n🔵 Chargement des commentaires…\n")
for _ in range(10):
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)
time.sleep(3)

# -------------------------------------------------------------
# 4) EXTRACTION COMMENTAIRES + PROFILE IDS + DATE + REACTIONS
# -------------------------------------------------------------
comment_blocks = driver.find_elements(
    By.XPATH,
    "//div[contains(@aria-label, 'Commentaire') or contains(@aria-label, 'Comment')]"
)

results = []

for block in comment_blocks:
    # Profile URL / ID
    try:
        profile_url = block.find_element(By.XPATH, ".//a[contains(@href,'/profile') or contains(@href,'facebook.com')]").get_attribute("href")
    except:
        profile_url = "Profil introuvable"

    # Commentaire
    try:
        comment = block.find_element(By.XPATH, ".//div[@data-ad-preview='message']").text
    except:
        try:
            comment = block.find_element(By.XPATH, ".//div[@dir='auto']").text
        except:
            comment = "Commentaire introuvable"

    # Date / Heure
    try:
        # Les Reels affichent la date dans le lien contenant l'info de temps
        date_time = block.find_element(By.XPATH, ".//a[contains(@href,'/story.php') or contains(@href,'/reel/')]").text
        if date_time.strip() == "":
            # fallback: chercher un span avec 'il y a' ou 'ago'
            date_time = block.find_element(By.XPATH, ".//span[contains(text(),'il y a') or contains(text(),'ago')]").text
    except:
        date_time = "Date introuvable"

    # Réactions (likes sur commentaire)
    try:
        reactions = block.find_element(By.XPATH, ".//span[contains(@aria-label,'like') or contains(@aria-label,'J’aime')]").text
        if reactions == "":
            reactions = "0"
    except:
        reactions = "0"

    results.append((profile_url, comment, date_time, reactions))

# -------------------------------------------------------------
# 5) AFFICHAGE
# -------------------------------------------------------------
print("\n===============================")
print("💬 COMMENTAIRES EXTRATS")
print("===============================\n")

if len(results) == 0:
    print("❌ Aucun commentaire détecté.")
else:
    for profile_url, comment, date_time, reactions in results:
        print(f"🆔 Profile : {profile_url}")
        print(f"💬 Commentaire : {comment}")
        print(f"⏰ Date / Heure : {date_time}")
        print(f"❤️ Réactions : {reactions}")
        print("-------------------------")
