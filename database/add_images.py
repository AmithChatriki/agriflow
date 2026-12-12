"""
Adds a product photo to every seeded product.

    python database/add_images.py           # only products that have no photo yet
    python database/add_images.py --force   # replace every product's photo

Photos are free-licence images from Pexels (https://www.pexels.com/license/):
free to use, no attribution needed. Each one is downloaded at 800 px wide,
uploaded to the "product-images" bucket in Supabase Storage, and linked to the
product. Uses SUPABASE_URL and SUPABASE_SERVICE_KEY from .env.
"""
import os
import sys
import urllib.request
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
sb = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_KEY"])
BUCKET = "product-images"

# product name -> Pexels photo id
PHOTOS = {
    "Tomatoes": 39815348,
    "Green Beans": 36525890,
    "Brinjal (Green Round)": 32421446,
    "Ladies Finger (Bhindi)": 39284004,
    "Drumsticks": 20466259,
    "Green Chillies": 10899475,
    "Sona Masuri Rice (1 year old)": 6086556,
    "Ragi (Finger Millet)": 18275951,
    "Organic Jaggery Blocks": 37863445,
    "Tender Coconuts": 35620444,
    "Yelakki Bananas": 30543146,
    "Bangalore Blue Grapes": 33729126,
    "Pomegranate (Bhagwa)": 20349779,
    "Guava": 38542293,
    "Papaya (Red Lady)": 28613331,
    "Potatoes": 15428958,
    "Cabbage": 6316537,
    "Cauliflower": 32640196,
    "Carrots": 41499025,
    "Coorg Black Pepper": 8559086,
    "Coorg Mandarin Oranges": 4074999,
    "Green Cardamom": 8217944,
    "Wild Forest Honey": 5634212,
    "Coffee Powder (80:20)": 5908468,
    "Byadgi Dry Red Chillies": 6902055,
    "Turmeric Powder": 7925765,
    "Toor Dal": 14965274,
    "Jowar (White Sorghum)": 39971848,
    "Onions": 22668491,
    "Groundnuts (Raw)": 35237494,
    "Fresh Cow Milk": 4324359,
    "Thick Curd": 29684991,
    "Desi Cow Ghee": 20689447,
    "Fresh Paneer": 19460144,
    "Country Chicken Eggs": 37919439,
    "Palak (Spinach)": 38571502,
    "Coriander Leaves": 38457037,
}


def ensure_bucket():
    try:
        sb.storage.get_bucket(BUCKET)
    except Exception:
        sb.storage.create_bucket(BUCKET, options={"public": True})


def download(photo_id):
    url = (f"https://images.pexels.com/photos/{photo_id}/pexels-photo-{photo_id}.jpeg"
           "?auto=compress&cs=tinysrgb&w=800")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def main():
    force = "--force" in sys.argv
    ensure_bucket()
    products = sb.table("products").select("id, name, farmer_id, image_url").execute().data

    done = skipped = 0
    missing = []
    for p in products:
        photo_id = PHOTOS.get(p["name"])
        if photo_id is None:
            missing.append(p["name"])
            continue
        if p["image_url"] and not force:
            skipped += 1
            continue
        try:
            data = download(photo_id)
            path = f"{p['farmer_id']}/pexels-{photo_id}.jpg"
            sb.storage.from_(BUCKET).upload(
                path, data, {"content-type": "image/jpeg", "upsert": "true"}
            )
            url = sb.storage.from_(BUCKET).get_public_url(path).rstrip("?")
            sb.table("products").update({"image_url": url}).eq("id", p["id"]).execute()
            done += 1
            print(f"  added  {p['name']}")
        except Exception as e:
            print(f"  FAILED {p['name']}: {e}")

    print(f"\nAdded {done} photos, skipped {skipped} that already had one.")
    if missing:
        print("No photo chosen for:", ", ".join(missing))


if __name__ == "__main__":
    main()
