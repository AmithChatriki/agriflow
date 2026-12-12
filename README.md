# AgriFlow

A Direct Farm-to-Consumer web platform that connects farmers with buyers and removes middlemen. Farmers list their produce at their own prices, and consumers browse, order and review it directly.

## Problem

Farmers usually sell through several intermediaries (local traders, wholesalers, distributors, retailers). Each one adds a margin, so farmers earn less and consumers pay more. AgriFlow gives farmers a direct channel to customers.

## Features

**Farmer**
- Sign up and log in
- Add, edit, hide and delete products, with a product photo
- Add a UPI ID to receive payments directly, and confirm UPI payments
- See incoming orders and update them: accepted, shipped, delivered

**Consumer**
- Sign up and log in
- Browse, search and filter products by category
- See average ratings on each product
- Add to cart and place an order (cash on delivery or UPI)
- Pay by UPI QR code or UPI app link, then submit the UPI reference (UTR)
- View order history and cancel an order before it is accepted
- Review a product after it is delivered

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React (Vite), React Router |
| Backend | Python (Flask) |
| Database and login | Supabase (PostgreSQL) |
| Hosting (optional) | Vercel |

## How it works

<p align="center">
  <img src="docs/agriflow_block_diagram.png" alt="AgriFlow system architecture" width="480">
</p>

The React frontend sends API requests to the Flask backend, which checks the user's login and role and then reads or writes data in Supabase (PostgreSQL).

## Database tables

`profiles`, `products`, `orders`, `order_items`, `reviews`

## Screenshots

| Home | Cart |
|---|---|
| ![Home](docs/screenshots/home.png) | ![Cart](docs/screenshots/cart.png) |

| Farmer products | Farmer orders |
|---|---|
| ![Farmer products](docs/screenshots/farmer-products.png) | ![Farmer orders](docs/screenshots/farmer-orders.png) |

## Running it locally

You need Python 3.10+, Node.js 18+ and a free Supabase project.

### 1. Clone

```bash
git clone https://github.com/AmithChatriki/agriflow.git
cd agriflow
```

### 2. Database

1. Create a project at supabase.com.
2. Open the SQL Editor and run the table setup script from `database/schema.sql`.
   If your database was created before UPI support, run `database/migration_upi_images.sql` once instead.
3. Product photos are stored in a public Supabase Storage bucket called `product-images`. The backend creates it on the first upload.

### 3. Backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and fill in your Supabase details:

```
SUPABASE_URL=your_project_url
SUPABASE_SERVICE_KEY=your_secret_key
```

Never commit `.env`. It is already listed in `.gitignore`.

Start the server:

```bash
python backend/app.py
```

### 4. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

### 5. Try it

1. Sign up as a farmer and add a product.
2. Log out, sign up as a consumer, and place an order.
3. Log back in as the farmer and move the order to delivered.
4. Log in as the consumer again and leave a review.

## Deploying to Vercel

The frontend and the Flask backend deploy together as one Vercel project. `vercel.json` builds the React app and sends every `/api/*` request to `api/index.py`, which runs the Flask app as a serverless function.

1. On Vercel, choose Import Project and pick this repository. Keep the root directory as the repository root.
2. Add two environment variables: `SUPABASE_URL` and `SUPABASE_SERVICE_KEY`.
3. Deploy. Every push to `main` redeploys automatically.

## API overview

| Method | Endpoint | Who |
|---|---|---|
| POST | `/api/auth/signup`, `/api/auth/login` | Everyone |
| GET | `/api/products` | Everyone |
| POST, PUT, DELETE | `/api/products` | Farmer |
| GET | `/api/farmer/products`, `/api/farmer/orders` | Farmer |
| PUT | `/api/orders/<id>/status` | Farmer |
| POST, GET | `/api/orders` | Consumer |
| PUT | `/api/orders/<id>/cancel` | Consumer |
| GET, POST | `/api/products/<id>/reviews` | Read: everyone, write: consumer |

## Notes and limitations

- UPI payments go straight from the customer's UPI app to the farmer's UPI ID, so there are no gateway fees. The app cannot see the bank, so the farmer confirms each payment after checking their UPI app.
- A UPI order can contain products from one farmer only.
- One order has one status, even if the cart contains products from different farmers.
- This is a college project and has not been hardened for production use.

## Team

Add team member names here.