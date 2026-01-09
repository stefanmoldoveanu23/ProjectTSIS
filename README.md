# Multi-Depot Delivery Optimization Platform

A full-stack delivery routing system that uses automated planning (unified_planning library with ENHSP engine) to solve the Vehicle Routing Problem with capacity constraints and multi-depot support.

## Architecture

### Backend

-   **Framework**: FastAPI (Python)
-   **Database**: Firebase Firestore
-   **Planning Engine**: unified_planning with OPT-ENHSP
-   **Distance Calculation**: OSMnx (OpenStreetMap road networks) with Haversine fallback
-   **Authentication**: JWT with role-based access control (Admin, Manager, Courier)

### Frontend

-   **Framework**: React + TypeScript
-   **State Management**: React Query
-   **Routing**: React Router
-   **Maps**: Leaflet + OSRM for route visualization
-   **HTTP Client**: Axios with JWT interceptors

## Problem Formulation

The system models delivery routing as a Traveling Salesperson Problem (TSP) with the following characteristics:

**Planning Problem (PDDL-based):**

-   **Types**: Node (locations)
-   **Fluents**:
    -   `is_at(Node): Bool` - current courier location
    -   `visited(Node): Bool` - visited status
    -   `total_distance: Real` - cumulative distance traveled
-   **Actions**: `move(from, to)` with distance costs
-   **Goal**: Visit all delivery locations and return to warehouse
-   **Optimization**: Minimize `total_distance` using `MinimizeExpressionOnFinalState`

**Solver**: OPT-ENHSP (A\* search with admissible heuristics) for optimal solutions, with automatic fallback to nearest-neighbor heuristic for larger problem instances.

## System Components

### Core Modules

**Backend:**

```
backend/
├── controllers/          # API route handlers (user, courier, manager, warehouse, package, optimizer)
├── services/            # Business logic layer
├── models/              # Pydantic schemas and data models
├── optimizer/
│   ├── planner.py       # TSP solver using unified_planning
│   ├── assignment.py    # Package-to-courier assignment algorithms
│   └── engine.py        # Optimization orchestration
└── utils/
    ├── distance.py      # Haversine distance calculation
    ├── realistic_distance.py  # OSMnx road network distances
    └── firestore.py     # Firebase connection
```

**Frontend:**

```
frontend/src/
├── pages/               # Route components (Admin, Manager, Courier, Comparison)
├── components/          # Reusable UI components (RouteMap, ProtectedRoute)
├── contexts/            # React contexts (AuthContext)
├── hooks/               # React Query hooks
├── api/                 # API client with Axios
└── types/               # TypeScript interfaces
```

### Key Algorithms

**1. Package Assignment** (`optimizer/assignment.py`)

-   Greedy capacity-aware assignment based on warehouse proximity
-   Supports single-warehouse and cross-warehouse couriers
-   Respects vehicle capacity constraints (motorcycle: 30kg, car: 200kg, van: 1000kg)

**2. Route Optimization** (`optimizer/planner.py`)

-   Formulates TSP as numeric planning problem
-   Uses ENHSP for problems up to ~15 locations
-   Falls back to nearest-neighbor heuristic for larger instances
-   Ensures round-trip routes (start and end at home warehouse)

**3. Distance Calculation** (`utils/realistic_distance.py`)

-   Primary: OSMnx shortest path on road network graph
-   Fallback: Haversine great-circle distance
-   Caches road network graph for performance

## API Endpoints

### Authentication

-   `POST /users/login` - User authentication
-   `POST /users/register/{manager|courier|admin}` - User registration
-   `PATCH /users/verify/{code}` - Email verification
-   `GET /users/authorized` - Check authentication status

### Resources (CRUD)

-   `/api/warehouses` - Warehouse management
-   `/api/packages` - Package management
-   `/api/couriers` - Courier management

### Optimization

-   `POST /api/optimize` - Run optimization (Admin only)
-   `POST /api/optimize/compare` - Compare naive vs optimized algorithms (Admin only)
-   `GET /couriers/{id}/routes` - Get courier route

## Setup

### Prerequisites

-   Python 3.10+
-   Node.js 18+
-   Java 17+ (for ENHSP)
-   Firebase project with Firestore enabled

### Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure Firebase
cp example.env .env
# Edit .env and set FIREBASE_CONFIG_PATH to your Firebase JSON key

# Seed database
python seed_data.py

# Start server
./start.sh
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## Database Schema

**Firestore Collections:**

-   `users` - User accounts with role-based types (Admin=0, Courier=1, Manager=2)
-   `warehouses` - Warehouse locations (lat, lng, name)
-   `packages` - Delivery packages (warehouse_id, destination, weight, status)
-   `couriers` - Courier profiles (vehicle_type, max_capacity, home_warehouse_id, cross_warehouse_enabled)
-   `routes` - Optimized delivery routes (courier_id, waypoints[], total_distance)

## Testing

```bash
cd backend
source venv/bin/activate
python test_auth.py  # Authentication flow tests
```

## Technical Notes

### ENHSP Limitations

-   Works reliably for problems with up to 10-15 locations
-   Requires Java runtime (configured via jenv or JAVA_HOME)
-   Returns INTERNAL_ERROR for oversized problems (triggers fallback)

### Distance Accuracy

-   OSMnx provides realistic road network distances (~50% longer than straight-line)
-   Graph is cached locally after first download (Bucharest, Romania)
-   Falls back to Haversine if OSMnx unavailable or routing fails

### Cross-Warehouse Support

-   Couriers with `cross_warehouse_enabled=true` can pick packages from any warehouse
-   Routes include intermediate warehouse stops (marked as orange on map)
-   Assignment algorithm prioritizes home warehouse packages first

### Map Visualization

-   Uses OSRM API to fetch actual road geometry for polylines
-   Displays directional arrows along routes
-   Color-coded routes with interactive selection
-   Split-color markers for home warehouse (green/red for start/end)

## Dependencies

**Backend:**

-   `fastapi~=0.128.0` - Web framework
-   `firebase-admin~=7.1.0` - Firestore client
-   `unified-planning[engines]~=1.3.0` - Planning library with ENHSP
-   `osmnx~=1.9.0` - Road network data
-   `networkx~=3.2` - Graph algorithms
-   `pyjwt[crypto]>=2.10.1` - JWT authentication
-   `bcrypt~=5.0.0` - Password hashing

**Frontend:**

-   `react@19.2.0` - UI framework
-   `@tanstack/react-query@5.90.16` - Server state management
-   `leaflet@1.9.4` - Map visualization
-   `react-router-dom@7.11.0` - Client-side routing
-   `axios@1.13.2` - HTTP client
