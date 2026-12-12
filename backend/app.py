import os
import re
import uuid
from functools import wraps
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_KEY"]

app = Flask(__name__)
CORS(app)

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


# ---------- Helpers ----------

def error(message, status=400):
    return jsonify({"error": message}), status


def login_required(roles=None):
    """Checks the login token and (optionally) the user's role."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            header = request.headers.get("Authorization", "")
            if not header.startswith("Bearer "):
                return error("Please log in first", 401)
            token = header.split(" ", 1)[1]

            try:
                user = supabase.auth.get_user(token).user
            except Exception:
                return error("Invalid or expired login", 401)
            if user is None:
                return error("Invalid or expired login", 401)

            profile = (
                supabase.table("profiles")
                .select("*")
                .eq("id", user.id)
                .execute()
                .data
            )
            if not profile:
                return error("Profile not found", 404)
            profile = profile[0]

            if roles and profile["role"] not in roles:
                return error("You are not allowed to do this", 403)

            request.profile = profile
            return f(*args, **kwargs)
        return wrapper
    return decorator


# ---------- Basic ----------

@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


# ---------- Auth ----------

@app.post("/api/auth/signup")
def signup():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    full_name = (data.get("full_name") or "").strip()
    role = data.get("role")

    if not email or not full_name:
        return error("Email and full name are required")
    if len(password) < 6:
        return error("Password must be at least 6 characters")
    if role not in ("farmer", "consumer"):
        return error("Role must be 'farmer' or 'consumer'")

    try:
        created = supabase.auth.admin.create_user(
            {"email": email, "password": password, "email_confirm": True}
        )
    except Exception as e:
        return error(f"Could not create account: {e}")

    user_id = created.user.id
    try:
        supabase.table("profiles").insert({
            "id": user_id,
            "full_name": full_name,
            "phone": data.get("phone"),
            "address": data.get("address"),
            "role": role,
        }).execute()
    except Exception as e:
        # Undo the login account if the profile could not be saved
        supabase.auth.admin.delete_user(user_id)
        return error(f"Could not save profile: {e}")

    return jsonify({"message": "Account created. Please log in."}), 201


@app.post("/api/auth/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    # Separate client so the main one stays unaffected by user sessions
    temp_client = create_client(SUPABASE_URL, SUPABASE_KEY)
    try:
        result = temp_client.auth.sign_in_with_password(
            {"email": email, "password": password}
        )
    except Exception:
        return error("Wrong email or password", 401)

    profile = (
        supabase.table("profiles")
        .select("*")
        .eq("id", result.user.id)
        .execute()
        .data
    )
    return jsonify({
        "access_token": result.session.access_token,
        "profile": profile[0] if profile else None,
    })


@app.get("/api/me")
@login_required()
def me():
    return jsonify(request.profile)


UPI_ID_PATTERN = re.compile(r"^[a-zA-Z0-9.\-_]{2,256}@[a-zA-Z]{2,64}$")


@app.put("/api/me/upi")
@login_required(roles=["farmer"])
def set_upi_id():
    """Farmers save the UPI ID that customers pay into."""
    upi_id = ((request.get_json(silent=True) or {}).get("upi_id") or "").strip()
    if upi_id and not UPI_ID_PATTERN.match(upi_id):
        return error("That does not look like a UPI ID (example: name@okaxis)")
    result = (
        supabase.table("profiles")
        .update({"upi_id": upi_id or None})
        .eq("id", request.profile["id"])
        .execute()
    )
    return jsonify(result.data[0])


# ---------- Image upload ----------

IMAGE_BUCKET = "product-images"
IMAGE_TYPES = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}
MAX_IMAGE_BYTES = 2 * 1024 * 1024  # 2 MB


def ensure_image_bucket():
    """Creates the public storage bucket the first time it is needed."""
    try:
        supabase.storage.get_bucket(IMAGE_BUCKET)
    except Exception:
        supabase.storage.create_bucket(IMAGE_BUCKET, options={"public": True})


@app.post("/api/upload")
@login_required(roles=["farmer"])
def upload_image():
    file = request.files.get("image")
    if file is None:
        return error("Please choose an image")
    ext = IMAGE_TYPES.get(file.mimetype)
    if not ext:
        return error("Only JPG, PNG or WEBP images are allowed")
    data = file.read()
    if len(data) > MAX_IMAGE_BYTES:
        return error("Image must be smaller than 2 MB")

    path = f"{request.profile['id']}/{uuid.uuid4().hex}.{ext}"
    try:
        ensure_image_bucket()
        supabase.storage.from_(IMAGE_BUCKET).upload(
            path, data, {"content-type": file.mimetype}
        )
    except Exception as e:
        return error(f"Could not upload image: {e}", 500)

    url = supabase.storage.from_(IMAGE_BUCKET).get_public_url(path)
    return jsonify({"url": url.rstrip("?")}), 201


# ---------- Products ----------

PRODUCT_FIELDS = ["name", "category", "description", "price",
                  "unit", "quantity", "image_url", "is_available"]


def add_rating(product):
    """Replaces the raw reviews list with an average rating and a count."""
    ratings = [r["rating"] for r in product.pop("reviews", [])]
    product["review_count"] = len(ratings)
    product["avg_rating"] = round(sum(ratings) / len(ratings), 1) if ratings else None
    return product


@app.get("/api/products")
def list_products():
    query = supabase.table("products").select("*, profiles(full_name, address), reviews(rating)")
    query = query.eq("is_available", True)

    category = request.args.get("category")
    search = request.args.get("search")
    if category:
        query = query.eq("category", category)
    if search:
        query = query.ilike("name", f"%{search}%")

    result = query.order("created_at", desc=True).execute()
    return jsonify([add_rating(p) for p in result.data])


@app.get("/api/products/<product_id>")
def get_product(product_id):
    result = (
        supabase.table("products")
        .select("*, profiles(full_name, address), reviews(rating)")
        .eq("id", product_id)
        .execute()
    )
    if not result.data:
        return error("Product not found", 404)
    return jsonify(add_rating(result.data[0]))


@app.get("/api/farmer/products")
@login_required(roles=["farmer"])
def my_products():
    result = (
        supabase.table("products")
        .select("*")
        .eq("farmer_id", request.profile["id"])
        .order("created_at", desc=True)
        .execute()
    )
    return jsonify(result.data)


@app.post("/api/products")
@login_required(roles=["farmer"])
def add_product():
    data = request.get_json(silent=True) or {}
    for field in ("name", "category", "price", "unit", "quantity"):
        if data.get(field) in (None, ""):
            return error(f"'{field}' is required")

    row = {k: data[k] for k in PRODUCT_FIELDS if k in data}
    row["farmer_id"] = request.profile["id"]

    try:
        result = supabase.table("products").insert(row).execute()
    except Exception as e:
        return error(f"Could not add product: {e}")
    return jsonify(result.data[0]), 201


@app.put("/api/products/<product_id>")
@login_required(roles=["farmer"])
def update_product(product_id):
    data = request.get_json(silent=True) or {}
    changes = {k: data[k] for k in PRODUCT_FIELDS if k in data}
    if not changes:
        return error("Nothing to update")

    try:
        result = (
            supabase.table("products")
            .update(changes)
            .eq("id", product_id)
            .eq("farmer_id", request.profile["id"])
            .execute()
        )
    except Exception as e:
        return error(f"Could not update product: {e}")
    if not result.data:
        return error("Product not found", 404)
    return jsonify(result.data[0])


@app.delete("/api/products/<product_id>")
@login_required(roles=["farmer"])
def delete_product(product_id):
    result = (
        supabase.table("products")
        .delete()
        .eq("id", product_id)
        .eq("farmer_id", request.profile["id"])
        .execute()
    )
    if not result.data:
        return error("Product not found", 404)
    return jsonify({"message": "Product deleted"})



# ---------- Orders ----------

@app.post("/api/orders")
@login_required(roles=["consumer"])
def place_order():
    data = request.get_json(silent=True) or {}
    items = data.get("items") or []
    address = (data.get("delivery_address") or request.profile.get("address") or "").strip()
    payment_method = data.get("payment_method")

    if not items:
        return error("Your cart is empty")
    if not address:
        return error("Delivery address is required")
    if payment_method not in ("cod", "upi"):
        return error("Payment method must be 'cod' or 'upi'")

    # Combine repeated products and validate quantities
    wanted = {}
    for item in items:
        pid = item.get("product_id")
        try:
            qty = float(item.get("quantity", 0))
        except (TypeError, ValueError):
            return error("Invalid quantity")
        if not pid or qty <= 0:
            return error("Each item needs a product_id and a quantity above 0")
        wanted[pid] = wanted.get(pid, 0) + qty

    try:
        found = supabase.table("products").select("*").in_("id", list(wanted)).execute().data
    except Exception:
        return error("Invalid product in cart")
    by_id = {p["id"]: p for p in found}

    # Check stock and calculate the total from database prices
    total = 0
    lines = []
    for pid, qty in wanted.items():
        p = by_id.get(pid)
        if not p or not p["is_available"]:
            return error("A product in your cart is no longer available")
        if qty > float(p["quantity"]):
            return error(f"Only {p['quantity']} {p['unit']} of {p['name']} left")
        total += float(p["price"]) * qty
        lines.append((p, qty))

    # UPI money goes straight to one farmer's UPI ID, so one farmer per UPI order
    if payment_method == "upi":
        farmer_ids = {p["farmer_id"] for p, _ in lines}
        if len(farmer_ids) > 1:
            return error("UPI works for one farmer per order. Please order from each farmer separately, or choose cash on delivery.")
        farmer = (
            supabase.table("profiles").select("upi_id")
            .eq("id", farmer_ids.pop()).execute().data
        )
        if not farmer or not farmer[0].get("upi_id"):
            return error("This farmer has not added a UPI ID yet. Please choose cash on delivery.")

    order = supabase.table("orders").insert({
        "consumer_id": request.profile["id"],
        "total_amount": round(total, 2),
        "delivery_address": address,
        "payment_method": payment_method,
        "payment_status": "pending",
    }).execute().data[0]

    try:
        supabase.table("order_items").insert([
            {
                "order_id": order["id"],
                "product_id": p["id"],
                "farmer_id": p["farmer_id"],
                "quantity": qty,
                "unit_price": p["price"],
            }
            for p, qty in lines
        ]).execute()
        for p, qty in lines:
            left = float(p["quantity"]) - qty
            supabase.table("products").update(
                {"quantity": left, "is_available": left > 0}
            ).eq("id", p["id"]).execute()
    except Exception as e:
        supabase.table("orders").delete().eq("id", order["id"]).execute()
        return error(f"Could not place order: {e}", 500)

    return jsonify(order), 201


@app.get("/api/orders")
@login_required(roles=["consumer"])
def my_orders():
    result = (
        supabase.table("orders")
        .select("*, order_items(*, products(name, unit), profiles(full_name, upi_id))")
        .eq("consumer_id", request.profile["id"])
        .order("created_at", desc=True)
        .execute()
    )
    return jsonify(result.data)


@app.put("/api/orders/<order_id>/cancel")
@login_required(roles=["consumer"])
def cancel_order(order_id):
    rows = (
        supabase.table("orders").select("*")
        .eq("id", order_id).eq("consumer_id", request.profile["id"])
        .execute().data
    )
    if not rows:
        return error("Order not found", 404)
    if rows[0]["status"] != "placed":
        return error("Only orders that are not yet accepted can be cancelled")

    # Put the stock back
    items = supabase.table("order_items").select("*").eq("order_id", order_id).execute().data
    for it in items:
        prod = supabase.table("products").select("quantity").eq("id", it["product_id"]).execute().data
        if prod:
            supabase.table("products").update({
                "quantity": float(prod[0]["quantity"]) + float(it["quantity"]),
                "is_available": True,
            }).eq("id", it["product_id"]).execute()

    supabase.table("orders").update({"status": "cancelled"}).eq("id", order_id).execute()
    return jsonify({"message": "Order cancelled"})


UTR_PATTERN = re.compile(r"^\d{12}$")


@app.put("/api/orders/<order_id>/upi-ref")
@login_required(roles=["consumer"])
def submit_upi_ref(order_id):
    """After paying in their UPI app, the customer sends the 12 digit UTR number."""
    utr = ((request.get_json(silent=True) or {}).get("upi_ref") or "").strip()
    if not UTR_PATTERN.match(utr):
        return error("The UPI reference (UTR) is the 12 digit number shown in your UPI app after paying")

    rows = (
        supabase.table("orders").select("*")
        .eq("id", order_id).eq("consumer_id", request.profile["id"])
        .execute().data
    )
    if not rows:
        return error("Order not found", 404)
    order = rows[0]
    if order["payment_method"] != "upi" or order["status"] == "cancelled":
        return error("This order does not need a UPI payment")
    if order["payment_status"] == "paid":
        return error("This order is already paid")

    updated = (
        supabase.table("orders")
        .update({"upi_ref": utr, "payment_status": "verifying"})
        .eq("id", order_id).execute()
    )
    return jsonify(updated.data[0])


@app.put("/api/orders/<order_id>/payment")
@login_required(roles=["farmer"])
def confirm_upi_payment(order_id):
    """The farmer checks their bank or UPI app and confirms or rejects the payment."""
    received = (request.get_json(silent=True) or {}).get("received")
    if not isinstance(received, bool):
        return error("'received' must be true or false")

    mine = (
        supabase.table("order_items").select("id")
        .eq("order_id", order_id).eq("farmer_id", request.profile["id"])
        .execute().data
    )
    if not mine:
        return error("Order not found", 404)

    order = supabase.table("orders").select("*").eq("id", order_id).execute().data[0]
    if order["payment_method"] != "upi":
        return error("This is not a UPI order")

    changes = (
        {"payment_status": "paid"} if received
        else {"payment_status": "pending", "upi_ref": None}
    )
    updated = supabase.table("orders").update(changes).eq("id", order_id).execute()
    return jsonify(updated.data[0])


@app.get("/api/farmer/orders")
@login_required(roles=["farmer"])
def farmer_orders():
    result = (
        supabase.table("order_items")
        .select("*, products(name, unit), "
                "orders(id, status, payment_method, payment_status, upi_ref, delivery_address, created_at, "
                "profiles(full_name, phone))")
        .eq("farmer_id", request.profile["id"])
        .execute()
    )
    return jsonify(result.data)


@app.put("/api/orders/<order_id>/status")
@login_required(roles=["farmer"])
def update_order_status(order_id):
    new_status = (request.get_json(silent=True) or {}).get("status")
    if new_status not in ("accepted", "shipped", "delivered"):
        return error("Status must be accepted, shipped or delivered")

    mine = (
        supabase.table("order_items").select("id")
        .eq("order_id", order_id).eq("farmer_id", request.profile["id"])
        .execute().data
    )
    if not mine:
        return error("Order not found", 404)

    current = supabase.table("orders").select("status, payment_method").eq("id", order_id).execute().data[0]
    if current["status"] in ("cancelled", "delivered"):
        return error(f"This order is already {current['status']}")

    changes = {"status": new_status}
    if new_status == "delivered" and current["payment_method"] == "cod":
        changes["payment_status"] = "paid"   # cash collected on delivery
    updated = supabase.table("orders").update(changes).eq("id", order_id).execute()
    return jsonify(updated.data[0])


# ---------- Reviews ----------

@app.get("/api/products/<product_id>/reviews")
def product_reviews(product_id):
    result = (
        supabase.table("reviews")
        .select("*, profiles(full_name)")
        .eq("product_id", product_id)
        .order("created_at", desc=True)
        .execute()
    )
    return jsonify(result.data)


@app.post("/api/products/<product_id>/reviews")
@login_required(roles=["consumer"])
def add_review(product_id):
    data = request.get_json(silent=True) or {}
    try:
        rating = int(data.get("rating"))
    except (TypeError, ValueError):
        return error("Rating must be a number from 1 to 5")
    if not 1 <= rating <= 5:
        return error("Rating must be a number from 1 to 5")

    # Only people who received this product can review it
    bought = (
        supabase.table("order_items")
        .select("id, orders!inner(status, consumer_id)")
        .eq("product_id", product_id)
        .eq("orders.consumer_id", request.profile["id"])
        .eq("orders.status", "delivered")
        .execute().data
    )
    if not bought:
        return error("You can review a product only after it is delivered", 403)

    result = supabase.table("reviews").upsert({
        "product_id": product_id,
        "consumer_id": request.profile["id"],
        "rating": rating,
        "comment": data.get("comment"),
    }, on_conflict="product_id,consumer_id").execute()
    return jsonify(result.data[0]), 201


if __name__ == "__main__":
    app.run(debug=True, port=5001)
