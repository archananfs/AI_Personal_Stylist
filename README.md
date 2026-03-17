# AI Personal Stylist - Wardrobe Outfit Recommendation System

A production-quality AI-powered personal stylist that analyzes your wardrobe and generates outfit recommendations using computer vision and recommendation systems.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-2.1-red.svg)
![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)

## Features

- **Upload & Analyze**: Upload clothing images; **BLIP** generates a short description (e.g. "red striped t-shirt"); categories are **tshirt, tops, bottoms, shoes, bags**
- **Wardrobe Database**: Store items with embeddings and AI-generated names
- **Outfit Recommendations**: Rule-based + ML-based (embedding similarity) engines
- **Analytics Dashboard**: Streamlit dashboard with wardrobe stats and compatibility scores
- **Save Outfits**: Save outfits by occasion (casual, formal, work, etc.)

## System Architecture

```
Frontend (Next.js + Tailwind)  →  FastAPI REST API  →  ML Pipeline (PyTorch)
                                        ↓
                              MySQL
                                        ↓
                              Streamlit Dashboard
```

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Docker & Docker Compose (optional)
- MySQL 8+ (or use Docker)

### 1. Clone & Setup Backend

```bash
cd ai-stylist-project
python -m venv venv
# Windows: venv\Scripts\activate
# Unix: source venv/bin/activate
pip install -r requirements.txt
```

### 2. Environment Variables

Create `.env` in the project root (copy from `.env.example`). **Use the same MySQL username and password you use to log in to MySQL.**

```env
DATABASE_URL=mysql+pymysql://YOUR_USER:YOUR_PASSWORD@localhost:3306/ai_stylist
SECRET_KEY=your-secret-key
UPLOAD_DIR=./uploads
```

**Local MySQL setup (if you see "Access denied"):**

1. Open MySQL as admin (e.g. MySQL Workbench, or `mysql -u root -p`).
2. Create the database and (optionally) a dedicated user:

```sql
CREATE DATABASE ai_stylist CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Option A: use your existing root user – then in .env use root and its password.

-- Option B: create a dedicated user (replace YOUR_PASSWORD with a real password):
CREATE USER 'stylist'@'localhost' IDENTIFIED BY 'YOUR_PASSWORD';
GRANT ALL PRIVILEGES ON ai_stylist.* TO 'stylist'@'localhost';
FLUSH PRIVILEGES;
```

3. In `.env`, set:
   - **Option A:** `DATABASE_URL=mysql+pymysql://root:YOUR_ROOT_PASSWORD@localhost:3306/ai_stylist`
   - **Option B:** `DATABASE_URL=mysql+pymysql://stylist:YOUR_PASSWORD@localhost:3306/ai_stylist`

### 3. Database

```bash
# Create DB (MySQL: create database ai_stylist; then run app - tables are created on startup)
# Or use: python -c "from api.database import init_db; init_db()"
python -c "from api.database import init_db; init_db()"
```

### 4. Run API

Start the FastAPI backend so the frontend and dashboard can talk to it. Run this from the **project root** (`ai-stylist-project/`), with your virtual environment activated.

```bash
uvicorn api.fastapi_app:app --reload --host 0.0.0.0 --port 8000
```

- **What it does:** Starts the REST API that handles user sign-up/login, image uploads, wardrobe storage, and outfit generation. Tables are created automatically on first run if they don’t exist.
- **When it’s ready:** You’ll see something like `Uvicorn running on http://0.0.0.0:8000`. Leave this terminal open.
- **Check it:** Open [http://localhost:8000/docs](http://localhost:8000/docs) in a browser to use the interactive API documentation (Swagger UI). You can test endpoints like `GET /health` there.
- **Tip:** Use a **separate terminal** for the next steps so the API keeps running.

---

### 5. Run Streamlit Dashboard

Start the analytics dashboard for wardrobe stats and outfit suggestions. Run this from the **project root**, in a **new terminal**, with the same virtual environment activated. The API (step 4) should already be running.

```bash
streamlit run dashboard/streamlit_app.py --server.port 8501
```

- **What it does:** Launches a Streamlit app that shows your wardrobe overview, color and category charts, generated outfit suggestions, and saved outfits. It calls the API from step 4 to fetch data.
- **When it’s ready:** The terminal will show a local URL (e.g. `http://localhost:8501`) and may open the dashboard in your browser automatically.
- **How to use it:** Open [http://localhost:8501](http://localhost:8501). In the **sidebar**, paste your **API token** (you get this after logging in via the frontend or via the API `/token` endpoint). Without a token, the dashboard will ask you to log in via the API first.
- **Tip:** Get a token by registering and logging in on the frontend (step 6), then copy the token from the browser (e.g. from DevTools → Application → Local Storage, key `ai_stylist_token`) and paste it into the dashboard sidebar.

---

### 6. Run Frontend

Start the Next.js web app so you can register, log in, upload clothing, and get outfit recommendations. Run this from a **new terminal**. You can use the project root and then `cd frontend`, or open the `frontend` folder directly.

```bash
cd frontend
npm install
npm run dev
```

On **Windows (PowerShell)** you can run:

```powershell
cd frontend; npm install; npm run dev
```

- **What it does:** Installs Node dependencies (first time only) and starts the Next.js dev server. The app lets you create an account, sign in, upload clothing photos, view your wardrobe, generate outfit suggestions, and save outfits by occasion.
- **When it’s ready:** You’ll see something like `Ready on http://localhost:3000`. Open [http://localhost:3000](http://localhost:3000) in your browser.
- **First-time flow:**  
  1. Click **Create account** and register with a name, email, and password.  
  2. Sign in with the same email and password.  
  3. Use **Upload clothing** to add images; the AI will detect type, color, and style.  
  4. Add at least two items, then click **Generate outfits** and optionally save suggestions.
- **Tip:** The frontend is configured to call the API at `http://localhost:8000` by default. If your API runs on a different host or port, set `NEXT_PUBLIC_API_URL` in `frontend/.env.local`.

---

**Troubleshooting: "Failed to fetch" when registering or logging in**

This usually means the browser cannot reach the backend API:

1. **Start the API first.** In a terminal (from the project root, with your venv activated), run:
   ```bash
   uvicorn api.fastapi_app:app --reload --host 0.0.0.0 --port 8000
   ```
   Keep this running, then open the frontend at http://localhost:3000.

2. **Check the URL.** The frontend calls `http://localhost:8000` by default. If your API runs on another port or machine, create `frontend/.env.local` with:
   ```env
   NEXT_PUBLIC_API_URL=http://YOUR_HOST:YOUR_PORT
   ```
   Then restart the frontend (`npm run dev`).

3. **Verify the API.** Open http://localhost:8000/health in your browser. You should see `{"status":"ok"}`. If that fails, the API is not running or not reachable.

### Docker (All-in-One)

```bash
docker-compose up --build
```

- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Dashboard: http://localhost:8501
- Frontend: http://localhost:3000

## Project Structure

```
ai-stylist-project/
├── data/                 # Datasets (DeepFashion, etc.)
├── notebooks/            # EDA.ipynb
├── models/               # train_clothing_model.py, evaluation
├── src/                  # image_processing, feature_extraction, recommendation_engine
├── api/                  # FastAPI app, routes, DB models
├── dashboard/            # Streamlit app
├── frontend/             # Next.js app
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/upload-clothing` | Upload image, get attributes + store in wardrobe |
| GET | `/wardrobe` | List user's clothing items |
| DELETE | `/wardrobe/{item_id}` | Delete a clothing item from the wardrobe |
| POST | `/generate-outfit` | Generate outfit recommendations |
| GET | `/outfits` | List saved outfits |
| POST | `/save-outfit` | Save an outfit with occasion |

## Naming and categories

- **Display names**: On upload, the image is described with **BLIP** (Salesforce/blip-image-captioning-base). The caption is stored as `display_name` (e.g. "a red and white striped shirt"). Set `USE_BLIP_NAMING=0` in `.env` to use "color + type" instead (faster, no download).
- **Categories**: Every item is classified into one of **tshirt**, **tops**, **bottoms**, **shoes**, **bags**. Outfit rules use these categories.

**Existing database:** If you already have a `clothing_items` table, add the new column:
```sql
ALTER TABLE clothing_items ADD COLUMN display_name VARCHAR(255) NULL;
```

## ML Pipeline

1. **Image Preprocessing** → resize, normalize
2. **Clothing Detection** → ResNet backbone
3. **BLIP** → image caption as display name
4. **Attribute Prediction** → category (tshirt/tops/bottoms/shoes/bags), color, pattern, season, style
5. **Recommendation** → rule-based combos + vector similarity

## Datasets

- **DeepFashion**: Clothing attributes
- **Fashion-MNIST**: Quick experimentation
- **Polyvore Outfit**: Outfit compatibility (optional)

## License

MIT
