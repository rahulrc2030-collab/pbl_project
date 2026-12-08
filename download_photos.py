import csv
import os
import re
import time
import requests
from monuments import BASE, file_name, get_image, load_monuments

# Put your own email here. Wikimedia asks to know who is calling.
HEADERS = {"User-Agent": "HeritageStudentProject/0.1 (rrc44333@gmail.com)"}
FOLDER = os.path.join(BASE, "static", "images")


SEARCH_NAMES = {
    "Buddhist Remains, Piprahwa & Ganwaria": "Piprahwa stupa",
    "Excavated Remains, Sahet – Mahet": "Sravasti ruins",
    "Gwalior Fort ( Centrally Protected Monument )": "Gwalior Fort",
    "Palace within Burhanpur Fort": "Burhanpur Fort",
    "Hills Of Nagarjunkonda With Ancient Remains": "Nagarjunakonda",
    "Rock- cut Caves, Udaigiri & Khandagiri": "Udayagiri Khandagiri Caves",
    "Buddhist Remains, Ratnagiri": "Ratnagiri Odisha",
    "Tiger headed Rock-cut Temple, Saluvankuppam": "Tiger Cave Saluvankuppam",
    "Tomb of Ibrahim Rauza, Vijayapura": "Ibrahim Rauza",
    "Jain Temple & Sculpture Gallery,Lakkundi": "Lakkundi Jain temple",
    "Bishnudol Temple, Sibsagar": "Vishnudol Sivasagar",
    "Group of Four Maidans, Charaideo": "Charaideo Maidam",
    "Ranghar Ruins, Sibsagar": "Rang Ghar",
    "Gupta & Varah Temple, Deogarh": "Dashavatara Temple Deogarh",
    "Excavated Remains, Sarnath": "Sarnath ruins",
    "Rock-cut Temples and Sculptures, Masrar": "Masroor rock cut temple",
    "Tirumayyam Fort": "Thirumayam Fort",
    "Cave with Inscription, Sittannavasal": "Sittanavasal cave",
    "Tirumalai Nayak’s Palace,Srivilliputtur": "Srivilliputhur palace",
    "Asokan Rock Edict, Junagadh": "Ashoka rock edict Junagadh",
    "Khaprakodia & Baba Pyare Buddhist Caves, Junagadh": "Baba Pyare caves",
    "Buddhish Caves, Junagadh": "Junagadh Buddhist caves",
    "Excavated Remains, Sahet – Mahet": "Jetavana Sravasti",
    "Group of Four Maidans, Charaideo": "Charaideo",
}

def get(url, **params):
    r = requests.get(url, params=params, headers=HEADERS, timeout=30)
    r.raise_for_status()
    time.sleep(1)  # be polite
    return r

def find_photo(name):
    """Search Wikimedia Commons (free photos). Return the first JPG or None."""
    data = get("https://commons.wikimedia.org/w/api.php",
               action="query", format="json", generator="search",
               gsrsearch=name.replace(",", " "), gsrnamespace=6, gsrlimit=5,
               prop="imageinfo", iiprop="url|extmetadata|mime", iiurlwidth=960).json()
    pages = data.get("query", {}).get("pages", {}).values()
    for page in sorted(pages, key=lambda p: p["index"]):
        info = page["imageinfo"][0]
        if info["mime"] == "image/jpeg":
            return info
    return None

os.makedirs(FOLDER, exist_ok=True)
for m in load_monuments():
    name = m["name"]
    if get_image(name):
        continue
    try:
        info = find_photo(SEARCH_NAMES.get(name, name))
        if not info:
            print("Not found:", name)
            continue
        photo = get(info["thumburl"]).content
    except (requests.RequestException, ValueError) as e:
        print("ERROR:", name, e)
        continue
    with open(os.path.join(FOLDER, file_name(name) + ".jpg"), "wb") as f:
        f.write(photo)
    meta = info["extmetadata"]
    author = re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", "Unknown"))
    licence = meta.get("LicenseShortName", {}).get("value", "Check page")
    with open(os.path.join(BASE, "credits.csv"), "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([name, author.strip(), licence, info["descriptionurl"]])
    print("Saved:", name)