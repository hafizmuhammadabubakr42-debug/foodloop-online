# FoodLoop — Intelligent Food Redistribution Network

A zero-budget, teacher-demo web application for a DSA project. The website uses a C++17 engine for graph shortest paths (Dijkstra), hash-table lookup, a max-heap for ranked recipient matching, and a min-heap for pickup-deadline priority.

## Demo-only notice
All donors, recipient organizations, quantities, locations and contact details are fictional sample records. There is no public signup, donor registration, or public data submission. Allocations exist only in the running demo session and reset when the server restarts.

## Run locally
Requirements: Python 3.11+, g++ with C++17 support.

```bash
g++ -std=c++17 -O2 cpp/foodloop_engine.cpp -o foodloop_engine
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

On Windows, compile with:
```powershell
g++ -std=c++17 -O2 cpp/foodloop_engine.cpp -o foodloop_engine.exe
pip install -r requirements.txt
python app.py
```

## Deploy free
Create a Render Web Service from this GitHub repository and select **Docker** as the runtime. Render provides a free `.onrender.com` URL on its free web-service tier where available. Free instances may sleep after inactivity and wake slowly. No paid domain is required.

## Teacher demo flow
1. Open Dashboard and inspect the sample counts.
2. Open Find Food / Matching and select a sample donation.
3. View eligible organizations ranked by C++ matching score and shortest route.
4. Allocate to one organization.
5. Open Allocations to confirm the donation status and remaining capacity update.

## Matching score
`Score = 0.40D + 0.30C + 0.20P + 0.10R`
- D: distance suitability (closer is higher)
- C: remaining-capacity suitability
- P: pickup availability (1 for available)
- R: category preference (1 for preferred category)

Weights are illustrative project parameters, not validated real-world measures. Only eligible organizations are ranked. Expired donations and passed pickup deadlines are excluded.

## Important limitation
This is an academic demonstration, not a live food-safety, logistics, or emergency service. Real deployments require verified organizations, food-safety procedures, secure authentication, persistent storage, and operational monitoring.
