"""
Wipes the AgriFlow database and fills it with realistic demo data.

    python database/seed.py          # shows what would be deleted, changes nothing
    python database/seed.py --yes    # deletes everything and reseeds

Deletes: every login account, profile, product, order, order item, review and
uploaded product photo. Uses SUPABASE_URL and SUPABASE_SERVICE_KEY from .env.
"""
import os
import sys
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
sb = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_KEY"])

PASSWORD = "agriflow123"
NO_ID = "00000000-0000-0000-0000-000000000000"
BUCKET = "product-images"

FARMERS = [
    {"key": "ramesh", "full_name": "Ramesh Gowda", "phone": "9900000101",
     "address": "Hunsur, Mysuru district"},
    {"key": "lakshmamma", "full_name": "Lakshmamma", "phone": "9900000102",
     "address": "Srirangapatna, Mandya district"},
    {"key": "manjunath", "full_name": "Manjunath H", "phone": "9900000103",
     "address": "Chintamani, Chikkaballapur district"},
    {"key": "kavitha", "full_name": "Kavitha Poonacha", "phone": "9900000104",
     "address": "Madikeri, Kodagu district"},
    {"key": "basavaraj", "full_name": "Basavaraj Patil", "phone": "9900000105",
     "address": "Byadgi, Haveri district"},
    {"key": "shivanna", "full_name": "Shivanna", "phone": "9900000106",
     "address": "Hoskote, Bengaluru Rural district"},
]

CONSUMERS = [
    {"key": "priya", "full_name": "Priya Raghavan", "phone": "9900000201",
     "address": "14, 4th Cross, Jayanagar 4th Block, Bengaluru 560011"},
    {"key": "arjun", "full_name": "Arjun Hegde", "phone": "9900000202",
     "address": "22, 8th Main, Malleshwaram, Bengaluru 560003"},
]

# (farmer, name, category, unit, price, quantity, description)
PRODUCTS = [
    # Ramesh Gowda: vegetables from Hunsur
    ("ramesh", "Tomatoes", "Vegetables", "kg", 30, 120,
     "Firm, deep red country tomatoes picked at the half-ripe stage so they last a week. Good for rasam, sambar and chutney."),
    ("ramesh", "Green Beans", "Vegetables", "kg", 60, 45,
     "Tender stringless beans harvested every morning. Snap cleanly, ideal for palya and pulao."),
    ("ramesh", "Brinjal (Green Round)", "Vegetables", "kg", 40, 60,
     "Small green round brinjals with few seeds, the variety used for ennegai and vangi bath."),
    ("ramesh", "Ladies Finger (Bhindi)", "Vegetables", "kg", 50, 35,
     "Young, slender okra under 10 cm, picked before it turns fibrous."),
    ("ramesh", "Drumsticks", "Vegetables", "kg", 90, 25,
     "Long, fleshy drumsticks from our own moringa trees. Sold by weight, roughly 6 to 8 sticks per kg."),
    ("ramesh", "Green Chillies", "Vegetables", "kg", 70, 20,
     "Medium-hot green chillies, freshly picked. Stays fresh for 10 days in the fridge."),

    # Lakshmamma: paddy, sugarcane and coconut belt
    ("lakshmamma", "Sona Masuri Rice (1 year old)", "Grains", "kg", 68, 400,
     "Aged one year for fluffy, non-sticky rice. Single polished, grown along the Cauvery canal."),
    ("lakshmamma", "Ragi (Finger Millet)", "Grains", "kg", 55, 250,
     "Cleaned and stone-free ragi from our dryland plot. For ragi mudde, dosa and malt."),
    ("lakshmamma", "Organic Jaggery Blocks", "Other", "kg", 90, 150,
     "Chemical-free jaggery made in our village alemane from fresh Mandya sugarcane. Golden brown, no sulphur."),
    ("lakshmamma", "Tender Coconuts", "Other", "piece", 40, 200,
     "Green tender coconuts with plenty of sweet water. Cut on request at delivery."),
    ("lakshmamma", "Yelakki Bananas", "Fruits", "dozen", 70, 80,
     "Small, sweet Yelakki bananas ripened naturally without carbide."),

    # Manjunath H: Chikkaballapur fruit and vegetable belt
    ("manjunath", "Bangalore Blue Grapes", "Fruits", "kg", 80, 150,
     "Seeded Bangalore Blue grapes with a sweet-tart taste. Best for fresh juice."),
    ("manjunath", "Pomegranate (Bhagwa)", "Fruits", "kg", 150, 90,
     "Bhagwa pomegranates with deep red, juicy arils. Each fruit weighs about 250 to 350 g."),
    ("manjunath", "Guava", "Fruits", "kg", 60, 70,
     "Crunchy white-flesh guavas, picked just before fully ripe. Ripen in 2 to 3 days at room temperature."),
    ("manjunath", "Papaya (Red Lady)", "Fruits", "piece", 50, 60,
     "Red Lady papayas, about 1 to 1.5 kg each. Sent semi-ripe so they reach you in good shape."),
    ("manjunath", "Potatoes", "Vegetables", "kg", 35, 300,
     "Clean, medium-sized potatoes with thin skin. Good for curries, fries and bonda."),
    ("manjunath", "Cabbage", "Vegetables", "piece", 30, 100,
     "Tight, heavy cabbage heads of about 1 kg each."),
    ("manjunath", "Cauliflower", "Vegetables", "piece", 40, 80,
     "White, compact cauliflower heads with fresh green leaves."),
    ("manjunath", "Carrots", "Vegetables", "kg", 55, 110,
     "Sweet, bright orange carrots, washed and trimmed."),

    # Kavitha Poonacha: Kodagu plantation
    ("kavitha", "Coorg Black Pepper", "Spices", "kg", 720, 40,
     "Sun-dried bold pepper from our coffee estate. Strong aroma, cleaned and graded."),
    ("kavitha", "Coorg Mandarin Oranges", "Fruits", "kg", 90, 120,
     "Seasonal Coorg mandarins, loose-skinned and sweet. Available until the end of January."),
    ("kavitha", "Green Cardamom", "Spices", "kg", 2800, 8,
     "Bold green cardamom pods, 7 mm and above, from the hills of Kodagu."),
    ("kavitha", "Wild Forest Honey", "Other", "kg", 550, 30,
     "Raw, unprocessed honey collected from forest hives near our estate. It may crystallise in winter, which is natural."),
    ("kavitha", "Coffee Powder (80:20)", "Other", "kg", 600, 25,
     "Estate-grown Arabica and Robusta roasted and ground with 20% chicory for filter coffee."),

    # Basavaraj Patil: north Karnataka dryland crops
    ("basavaraj", "Byadgi Dry Red Chillies", "Spices", "kg", 380, 60,
     "Genuine Byadgi chillies: deep red colour, mild heat. Gives sambar and curry their colour."),
    ("basavaraj", "Turmeric Powder", "Spices", "kg", 280, 50,
     "Ground from our own dried turmeric fingers. No colour or starch added."),
    ("basavaraj", "Toor Dal", "Grains", "kg", 160, 200,
     "Unpolished toor dal, sorted and cleaned. Cooks soft for sambar and bele saaru."),
    ("basavaraj", "Jowar (White Sorghum)", "Grains", "kg", 50, 180,
     "Maldandi white jowar for rotti. Cleaned and dried."),
    ("basavaraj", "Onions", "Vegetables", "kg", 40, 350,
     "Medium red onions, field dried for better storage."),
    ("basavaraj", "Groundnuts (Raw)", "Grains", "kg", 140, 90,
     "Bold raw groundnuts, shelled. Good for chutney, oil and snacks."),

    # Shivanna: dairy and leafy greens near Bengaluru
    ("shivanna", "Fresh Cow Milk", "Dairy", "litre", 52, 80,
     "Unpasteurised milk from our desi cows, delivered within 6 hours of milking. Boil before use."),
    ("shivanna", "Thick Curd", "Dairy", "kg", 90, 40,
     "Set overnight from whole cow milk. Thick and mildly sour."),
    ("shivanna", "Desi Cow Ghee", "Dairy", "litre", 900, 15,
     "Made the traditional way from curd and churned butter. Granular texture and strong aroma."),
    ("shivanna", "Fresh Paneer", "Dairy", "kg", 420, 20,
     "Soft paneer made fresh every morning from full cream milk."),
    ("shivanna", "Country Chicken Eggs", "Other", "dozen", 150, 30,
     "Eggs from free-range country hens. Smaller than farm eggs, with darker yolks."),
    ("shivanna", "Palak (Spinach)", "Vegetables", "piece", 25, 60,
     "One large bunch, about 250 g. Washed and free of roots."),
    ("shivanna", "Coriander Leaves", "Vegetables", "piece", 15, 80,
     "One fresh bunch of coriander leaves with tender stems."),
]

# (consumer, [(product name, qty)], payment, status, payment_status, upi_ref)
ORDERS = [
    ("priya", [("Tomatoes", 2), ("Green Beans", 1)], "cod", "delivered", "paid", None),
    ("arjun", [("Ragi (Finger Millet)", 5), ("Organic Jaggery Blocks", 2)], "upi", "delivered", "paid", "403512887104"),
    ("priya", [("Pomegranate (Bhagwa)", 2)], "upi", "delivered", "paid", "403619002755"),
    ("arjun", [("Fresh Cow Milk", 2), ("Desi Cow Ghee", 1)], "cod", "accepted", "pending", None),
    ("priya", [("Bangalore Blue Grapes", 1)], "cod", "placed", "pending", None),
]

# (consumer, product name, rating, comment)
REVIEWS = [
    ("priya", "Tomatoes", 5, "Very fresh, lasted the whole week in the fridge."),
    ("priya", "Green Beans", 4, "Tender beans, a few were slightly bigger than I like."),
    ("arjun", "Ragi (Finger Millet)", 5, "Clean ragi with no stones. Mudde came out perfect."),
    ("arjun", "Organic Jaggery Blocks", 5, "Tastes like the jaggery from my grandmother's village."),
    ("priya", "Pomegranate (Bhagwa)", 4, "Sweet and juicy, one fruit had a small bruise."),
]


def all_rows(table):
    return sb.table(table).select("id").execute().data


def list_auth_users():
    users, page = [], 1
    while True:
        batch = sb.auth.admin.list_users(page=page, per_page=1000)
        users.extend(batch)
        if len(batch) < 1000:
            return users
        page += 1


def wipe():
    for table in ("reviews", "order_items", "orders", "products"):
        sb.table(table).delete().neq("id", NO_ID).execute()
    for user in list_auth_users():
        sb.auth.admin.delete_user(user.id)   # also deletes the profile (on delete cascade)
    sb.table("profiles").delete().neq("id", NO_ID).execute()

    try:
        storage = sb.storage.from_(BUCKET)
        paths = []
        for entry in storage.list():
            if entry.get("id") is None:  # a folder, one per farmer
                paths += [f"{entry['name']}/{f['name']}" for f in storage.list(entry["name"])]
            else:
                paths.append(entry["name"])
        if paths:
            storage.remove(paths)
    except Exception:
        pass  # bucket does not exist yet


def create_account(person, role):
    email = f"{person['key']}@agriflow.test"
    user = sb.auth.admin.create_user(
        {"email": email, "password": PASSWORD, "email_confirm": True}
    ).user
    sb.table("profiles").insert({
        "id": user.id,
        "full_name": person["full_name"],
        "phone": person["phone"],
        "address": person["address"],
        "role": role,
    }).execute()
    return user.id, email


def seed():
    ids, logins = {}, []
    for f in FARMERS:
        ids[f["key"]], email = create_account(f, "farmer")
        logins.append(("farmer", f["full_name"], email))
    for c in CONSUMERS:
        ids[c["key"]], email = create_account(c, "consumer")
        logins.append(("consumer", c["full_name"], email))

    rows = [{
        "farmer_id": ids[farmer], "name": name, "category": category, "unit": unit,
        "price": price, "quantity": qty, "description": desc, "is_available": True,
    } for farmer, name, category, unit, price, qty, desc in PRODUCTS]
    products = {p["name"]: p for p in sb.table("products").insert(rows).execute().data}

    for consumer, items, payment, status, pay_status, utr in ORDERS:
        total = sum(float(products[n]["price"]) * q for n, q in items)
        order = sb.table("orders").insert({
            "consumer_id": ids[consumer],
            "total_amount": round(total, 2),
            "delivery_address": next(c["address"] for c in CONSUMERS if c["key"] == consumer),
            "payment_method": payment,
            "payment_status": pay_status,
            "status": status,
            "upi_ref": utr,
        }).execute().data[0]
        sb.table("order_items").insert([{
            "order_id": order["id"],
            "product_id": products[n]["id"],
            "farmer_id": products[n]["farmer_id"],
            "quantity": q,
            "unit_price": products[n]["price"],
        } for n, q in items]).execute()

    sb.table("reviews").insert([{
        "product_id": products[name]["id"],
        "consumer_id": ids[consumer],
        "rating": rating,
        "comment": comment,
    } for consumer, name, rating, comment in REVIEWS]).execute()

    print(f"Seeded {len(products)} products, {len(ORDERS)} orders, {len(REVIEWS)} reviews.\n")
    print(f"All accounts use the password: {PASSWORD}")
    for role, name, email in logins:
        print(f"  {role:9} {name:18} {email}")


if __name__ == "__main__":
    counts = {t: len(all_rows(t)) for t in ("profiles", "products", "orders", "order_items", "reviews")}
    counts["login accounts"] = len(list_auth_users())
    print("Current data:", ", ".join(f"{v} {k}" for k, v in counts.items()))

    if "--yes" not in sys.argv:
        print("\nNothing changed. Run again with --yes to delete ALL of this and reseed.")
        sys.exit(0)

    wipe()
    print("Deleted all existing data.")
    seed()
