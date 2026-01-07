# Multi-Depot Delivery Optimization Platform

Full-stack delivery routing app using **unified_planning** with **OPT-ENHSP** for optimal TSP solving.

**Status:** ✅ Production Ready | **Optimization:** ✅ Provably Optimal (A\* search) | **Distances:** ✅ Realistic (OSMnx) | **Vehicles:** ✅ Realistic (motorcycle/car/van)

📖 **[Complete Technical Documentation](UNIFIED_PLANNING_INTEGRATION.md)**

---

## 🚀 Quick Start

### 1. Setup Firebase (First Time Only)

Your colleague gave you a Firebase JSON file. Here's how to use it:

```bash
# 1. Put the JSON file in backend/secrets/
cd backend
mkdir -p secrets
# Copy your firebase JSON file here, example:
# cp ~/Downloads/your-firebase-key.json secrets/firebase-key.json

# 2. Create .env file
cp example.env .env

# 3. Edit .env and set the path to your JSON file
# Open .env and change this line:
# FIREBASE_CONFIG_PATH=secrets/firebase-key.json
```

**Your `.env` should look like:**

```
FIREBASE_CONFIG_PATH=secrets/firebase-key.json
```

### 2. Install Backend

```bash
cd backend

# Create virtual environment (first time only)
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Seed Database (Optional but Recommended)

This populates Firebase with sample data (3 warehouses, 5 couriers, 20 packages):

```bash
# Make sure venv is activated and you're in backend/
python seed_data.py
```

You should see:

```
✓ Created 3 warehouses
✓ Created 5 couriers
✓ Created 20 packages
Database seeded successfully!
```

### 4. Start Backend

```bash
# Option 1: Use start script
./start.sh

# Option 2: Manual
source venv/bin/activate
uvicorn main:app --reload --port 8000
```

Backend runs at: **http://localhost:8000**

### 5. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: **http://localhost:5173**

### 6. Run Tests

```bash
cd backend
source venv/bin/activate
python test_flows.py
```

Expected: `✓ ALL TESTS PASSED (5/5)`

---

## ✨ Key Features

### 🤖 Unified Planning Integration

-   **Engine:** OPT-ENHSP (Optimal search with A\* and admissible heuristics)
-   **Problem:** TSP with numeric optimization (minimize total distance)
-   **Optimality:** Provably optimal solutions with automatic fallback to satisficing if needed
-   **Fallback:** Automatic nearest-neighbor for larger problems

### 🗺️ Realistic Distances

-   **Library:** OSMnx (OpenStreetMap data)
-   **Method:** Actual road network routing
-   **Fallback:** Haversine × 1.4 if OSMnx unavailable
-   **Accuracy:** ~50% more realistic than straight-line

### 🚗 Realistic Vehicle Types

| Vehicle    | Capacity | Use Case             |
| ---------- | -------- | -------------------- |
| Motorcycle | 30 kg    | Fast, small packages |
| Car        | 200 kg   | Standard delivery    |
| Van        | 1000 kg  | Bulk delivery        |

### 🏢 Multi-Depot Support

-   **Single-Warehouse Couriers:** Assigned to one warehouse
-   **Cross-Warehouse Couriers:** Can pick from multiple warehouses
-   **Smart Assignment:** Capacity-aware package distribution

### 📊 Algorithm Comparison

-   Compare naive (round-robin) vs optimized (OPT-ENHSP) assignments
-   Side-by-side metrics and route visualization
-   Real-time performance analysis with provably optimal routes

### 🗺️ Interactive Map Visualization

-   **Real Road Routes:** OSRM integration shows actual street paths (not straight lines)
-   **Directional Arrows:** Visual indicators showing route direction
-   **Color-Coded Routes:** 12 distinct colors for easy route identification
-   **Smart Markers:**
    -   Split-color marker (green/red) for home warehouse (start & end)
    -   Orange markers for intermediate warehouse pickups
    -   Numbered delivery stops
-   **Interactive Selection:** Click routes to highlight, hide others for clarity

---

## 📁 Project Structure

```
ProjectTSIS/
├── backend/
│   ├── database/
│   │   └── firestore.py          # Firebase connection
│   ├── models/
│   │   └── schemas.py             # Data models (Pydantic)
│   ├── optimizer/
│   │   ├── planner.py             # TSP solver (ENHSP)
│   │   ├── assignment.py          # Package assignment
│   │   └── engine.py              # Main orchestrator
│   ├── utils/
│   │   └── distance.py            # Haversine distance
│   ├── secrets/
│   │   └── firebase-key.json      # Your Firebase credentials (gitignored)
│   ├── .env                       # Environment config (gitignored)
│   ├── example.env                # Template for .env
│   ├── main.py                    # FastAPI app
│   ├── seed_data.py               # Database seeding
│   ├── test_flows.py              # Integration tests
│   ├── requirements.txt           # Python dependencies
│   └── start.sh                   # Start script
├── frontend/
│   ├── src/
│   │   ├── pages/                 # React pages
│   │   ├── components/            # Reusable components
│   │   ├── hooks/                 # React Query hooks
│   │   ├── api/                   # Axios client
│   │   └── types/                 # TypeScript types
│   └── package.json
└── README.md                      # This file
```

---

## 🔥 Firebase Setup (Detailed)

### What is Firebase?

Cloud database (Firestore) that stores:

-   Warehouses (locations where packages start)
-   Packages (items to deliver)
-   Couriers (delivery people)
-   Routes (optimized delivery paths)

### How to Connect

**Step 1: Get the JSON file**
Your colleague should give you a file like `endless-mariner-404716-firebase-adminsdk-xxxxx.json`

**Step 2: Place it in `backend/secrets/`**

```bash
cd backend
mkdir -p secrets
cp ~/path/to/firebase-key.json secrets/
```

**Step 3: Configure `.env`**

```bash
cd backend
cp example.env .env
# Edit .env:
FIREBASE_CONFIG_PATH=secrets/firebase-key.json
```

**Step 4: Test connection**

```bash
source venv/bin/activate
python seed_data.py
```

If it works, you'll see: `✓ Created 3 warehouses...`

### Troubleshooting Firebase

**Error: "Could not automatically determine credentials"**

-   Check `.env` file exists in `backend/`
-   Check path in `.env` is correct
-   Check JSON file exists at that path

**Error: "Permission denied"**

-   Your Firebase service account needs Firestore permissions
-   Ask colleague to grant "Cloud Datastore User" role

**Check what's in your database:**

-   Go to Firebase Console: https://console.firebase.google.com
-   Select your project
-   Click "Firestore Database"
-   You should see collections: `warehouses`, `packages`, `couriers`, `routes`

---

## 🎯 Features

### Core Features

-   **Distance Optimization** - TSP solved with ENHSP (numeric planning)
-   **Multi-depot Routing** - Packages from different warehouses
-   **Capacity Constraints** - Couriers have weight limits
-   **Cross-warehouse Support** - Couriers can pick from multiple warehouses
-   **Real-time Maps** - Interactive visualization with Leaflet

### Pages

1. **Admin Dashboard** (`/`) - View all data, trigger optimization, see routes
2. **Manager Portal** (`/manager`) - Create packages, manage pending deliveries
3. **Courier App** (`/courier`) - View assigned route, mark delivered
4. **Comparison** (`/comparison`) - Compare naive vs optimized algorithms

---

## 🛠️ Tech Stack

**Backend:**

-   FastAPI - Python web framework
-   Firebase (Firestore) - NoSQL database
-   unified_planning - Automated planning library
-   ENHSP - Numeric planning engine (requires Java)
-   Pydantic - Data validation

**Frontend:**

-   React + TypeScript - UI framework
-   React Query - Server state management
-   React Router - Navigation
-   Leaflet - Interactive maps
-   Axios - HTTP client

---

## 📊 How It Works

### 1. Data Flow

```
Manager creates package → Stored in Firebase
Admin clicks "Optimize" → Backend runs optimization
  ↓
Assignment: Packages → Couriers (capacity + proximity)
  ↓
TSP: For each courier, find shortest route (ENHSP)
  ↓
Routes saved to Firebase
  ↓
Frontend displays routes on map
```

### 2. TSP Formulation (unified_planning)

**Problem:** Find shortest path visiting all delivery locations

**Formulation:**

```python
Types: Node
Fluents:
  - at_node(Node) : Bool         # Current location
  - visited(Node) : Bool         # Already visited
  - total_distance : Real        # Cumulative distance

Actions (one per edge i→j):
  move_i_to_j:
    preconditions: at_node(i) AND NOT visited(j)
    effects:
      - NOT at_node(i)
      - at_node(j)
      - visited(j)
      - total_distance += distance[i,j]

Goal: visited(all nodes)
Minimize: total_distance
```

**Engine:** unified_planning automatically selects **ENHSP** (supports numeric planning)

### 3. Distance Calculation

Uses **Haversine formula** for great-circle distance between GPS coordinates:

```python
distance = haversine_distance(lat1, lng1, lat2, lng2)  # Returns km
```

---

## 📡 API Endpoints

### Warehouses

-   `POST /api/warehouses` - Create warehouse
-   `GET /api/warehouses` - List all
-   `GET /api/warehouses/{id}` - Get one

### Packages

-   `POST /api/packages` - Create package
-   `GET /api/packages` - List (filters: status, warehouse)
-   `PATCH /api/packages/{id}` - Update status
-   `DELETE /api/packages/{id}` - Delete

### Couriers

-   `POST /api/couriers` - Create courier
-   `GET /api/couriers` - List all
-   `PATCH /api/couriers/{id}` - Update

### Optimization

-   `POST /api/optimize` - Run optimization
-   `POST /api/optimize/compare` - Compare algorithms
-   `GET /api/routes/{courier_id}` - Get courier route

**Test API:**

```bash
# Check if backend is running
curl http://localhost:8000

# Get all warehouses
curl http://localhost:8000/api/warehouses

# Get all packages
curl http://localhost:8000/api/packages
```

---

## 🧪 Testing

### Run All Tests

```bash
cd backend
source venv/bin/activate
python test_flows.py
```

### What's Tested

1. ✅ Imports - All modules load
2. ✅ Distance Calculations - Haversine accuracy
3. ✅ Pydantic Models - Validation works
4. ✅ Assignment Algorithm - Packages assigned to couriers
5. ✅ TSP Solver - ENHSP solves with distance optimization

### Expected Output

```
✓ PASS: Imports
✓ PASS: Distance Calculations
✓ PASS: Pydantic Models
✓ PASS: Assignment Algorithm
✓ PASS: TSP Solver (unified_planning)
Results: 5/5 tests passed
✓ ALL TESTS PASSED
Selected planning engine: enhsp
```

---

## 🔧 Troubleshooting

### Backend won't start

**Error: "No module named 'fastapi'"**

```bash
cd backend
source venv/bin/activate  # Make sure venv is activated!
pip install -r requirements.txt
```

**Error: "Could not determine credentials"**

-   Check `backend/.env` exists
-   Check path in `.env` points to your Firebase JSON
-   Check JSON file exists

### Frontend won't start

**Error: "Cannot find module"**

```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### ENHSP not working

**Error: "INTERNAL_ERROR from ENHSP"**

-   Java not installed or not configured correctly
-   Install Java: `brew install openjdk` (macOS)
-   **Recommended:** Use jenv for Java version management

**Setup Java with jenv (recommended):**

```bash
# Install jenv if not already installed
brew install jenv

# Add Java 25 to jenv
jenv add $(/usr/libexec/java_home -v 25)

# Set Java 25 for this project
cd backend
jenv local 25

# Verify
java -version
# Should show: openjdk version "25.0.1"
```

**If jenv shims are broken:**

```bash
# Remove broken shim and rehash
rm -f ~/.jenv/shims/.jenv-shim
jenv rehash
```

### Tests failing

**Error: "Distance calculations wrong"**

-   Check coordinates are in decimal degrees (lat, lng)
-   Bucharest: ~44.4°N, 26.1°E

**Error: "Planning failed"**

-   Check Java is installed
-   Check ENHSP installed: `pip show unified-planning`

### Database issues

**Can't see data in Firebase Console**

-   Run seed script: `python seed_data.py`
-   Check you're looking at correct project
-   Check Firestore is enabled (not Realtime Database)

**Seed script fails**

-   Check `.env` file
-   Check Firebase JSON path
-   Check internet connection

---

## 📦 Dependencies

### Backend (`requirements.txt`)

```
fastapi~=0.128.0                    # Web framework
firebase-admin~=7.1.0               # Firebase SDK
dotenvy~=0.2.0                      # Load .env files
setuptools>=65.0.0                  # For ENHSP
unified-planning[engines]~=1.3.0    # Planning + ENHSP
uvicorn[standard]                   # ASGI server
pydantic~=2.0                       # Validation
```

### Frontend (`package.json`)

```json
{
	"react": "^19.2.0",
	"@tanstack/react-query": "^5.90.16",
	"axios": "^1.13.2",
	"leaflet": "^1.9.4",
	"react-leaflet": "^5.0.0",
	"react-router-dom": "^7.11.0"
}
```

---

## 🎓 Academic Value

### What Makes This Complex

1. **Automated Planning** - Uses AI planning library (not just algorithms)
2. **Numeric Planning** - Real-valued fluents with optimization
3. **Engine Abstraction** - unified_planning selects appropriate engine
4. **Multi-depot Routing** - More complex than single-depot TSP
5. **Capacity Constraints** - Real-world constraint handling
6. **Full-stack** - Complete application with modern tech

### Key Points for Presentation

-   "Uses **unified_planning** library with **ENHSP** engine for numeric planning"
-   "Formulates delivery routing as TSP with distance minimization"
-   "Automatic engine selection based on problem features"
-   "Demonstrates numeric fluents with increase effects"
-   "Real-world application with multi-depot constraints"

---

## 🚢 Deployment (Optional)

### Backend (Railway/Render)

1. Push to GitHub
2. Connect Railway/Render to repo
3. Set environment variable: `FIREBASE_CREDENTIALS_PATH`
4. Upload Firebase JSON as secret file
5. Deploy

### Frontend (Vercel/Netlify)

1. Push to GitHub
2. Connect Vercel/Netlify to repo
3. Set build command: `npm run build`
4. Set output directory: `dist`
5. Set environment variable: `VITE_API_URL`
6. Deploy

---

## 📝 Common Tasks

### Add a new warehouse

```bash
curl -X POST http://localhost:8000/api/warehouses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Warehouse West",
    "location": {"lat": 44.4, "lng": 26.0, "address": "Str. Example 1"}
  }'
```

### Add a new package

```bash
curl -X POST http://localhost:8000/api/packages \
  -H "Content-Type: application/json" \
  -d '{
    "warehouse_id": "warehouse-id-here",
    "destination": {"lat": 44.45, "lng": 26.1, "address": "Str. Delivery 5"},
    "weight": 2.5,
    "recipient_name": "John Doe",
    "recipient_phone": "+40123456789"
  }'
```

### Run optimization

```bash
curl -X POST http://localhost:8000/api/optimize
```

### Clear database (start fresh)

```python
# In Python console:
from utils.firestore import database

# Delete all collections
for collection in ['warehouses', 'packages', 'couriers', 'routes']:
    docs = database.collection(collection).stream()
    for doc in docs:
        doc.reference.delete()

# Re-seed
exec(open('seed_data.py').read())
```

---

## 🤝 Team Collaboration

### Git Workflow

```bash
# Pull latest
git pull origin main

# Create feature branch
git checkout -b feature/your-feature

# Make changes, commit
git add .
git commit -m "Add feature X"

# Push
git push origin feature/your-feature

# Create PR on GitHub
```

### Code Style

-   **Backend:** Follow PEP 8 (use `black` formatter)
-   **Frontend:** ESLint + Prettier (auto-format on save)

---

## 📚 Resources

### Documentation

-   [FastAPI Docs](https://fastapi.tiangolo.com/)
-   [unified_planning Docs](https://unified-planning.readthedocs.io/)
-   [Firebase Admin SDK](https://firebase.google.com/docs/admin/setup)
-   [React Query](https://tanstack.com/query/latest)
-   [Leaflet](https://leafletjs.com/)

### Useful Commands

```bash
# Backend
cd backend
source venv/bin/activate
./start.sh                    # Start server
python test_flows.py          # Run tests
python seed_data.py           # Seed database

# Frontend
cd frontend
npm run dev                   # Start dev server
npm run build                 # Build for production
npm run lint                  # Check code style

# Both
git status                    # Check changes
git log --oneline             # View commits
```

---

## 📄 License

Faculty project - TSIS 2026

---

## ✅ Status

-   **Backend:** ✅ Working (5/5 tests passing)
-   **Frontend:** ✅ Working (builds successfully)
-   **ENHSP:** ✅ Working (distance optimization)
-   **Firebase:** ✅ Connected
-   **Tests:** ✅ All passing

**Ready for demo!** 🎉
