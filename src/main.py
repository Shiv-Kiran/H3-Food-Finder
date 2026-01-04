from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import json
import h3
import time
import math

app = FastAPI()

# Allow Frontend to talk to Backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load data
with open('data/restaurants.json', 'r') as f:
    RESTAURANTS = json.load(f)
with open('data/spatial_index.json', 'r') as f:
    SPATIAL_INDEX = json.load(f)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371  # Earth radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * \
        math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return 2 * R * math.asin(math.sqrt(a))

@app.get("/search/brute")
def brute_search(lat: float, lng: float, radius: float):
    start_time = time.time()
    results = []
    scanned = 0
    
    for r in RESTAURANTS:
        scanned += 1
        dist = haversine(lat, lng, r['lat'], r['lng'])
        if dist <= radius:
            r_copy = r.copy()
            r_copy['distance'] = dist
            results.append(r_copy)
            
    # Sort by distance
    results.sort(key=lambda x: x['distance'])
    
    return {
        "results": results,
        "scanned": scanned,
        "time_ms": (time.time() - start_time) * 1000
    }

@app.get("/search/hex")
def hex_search(lat: float, lng: float, radius: float):
    start_time = time.time()
    results = []
    scanned = 0
    
    # 1. Get the center hex
    center_hex = h3.latlng_to_cell(lat, lng, 8)
    
    # 2. Determine how many "rings" to look out (Res 8 edge length ~0.461km)
    # k = radius / edge_length to cover the circle
    k = math.ceil(radius / 0.461)
    nearby_hexes = h3.grid_disk(center_hex, k)
    
    # 3. Only scan restaurants in these hexes
    for h_id in nearby_hexes:
        places = SPATIAL_INDEX.get(h_id, [])
        for p in places:
            scanned += 1
            dist = haversine(lat, lng, p['lat'], p['lng'])
            if dist <= radius:
                p_copy = p.copy()
                p_copy['distance'] = dist
                results.append(p_copy)
                
    # Sort by distance
    results.sort(key=lambda x: x['distance'])
                
    return {
        "results": results,
        "scanned": scanned,
        "time_ms": (time.time() - start_time) * 1000,
        "hexes_searched": list(nearby_hexes)
    }