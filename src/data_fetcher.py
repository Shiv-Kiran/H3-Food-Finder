import requests
import h3
import json
import os

# Bangalore Bounding Box (Approximate)
BBOX = "12.83,77.45,13.14,77.78"
H3_RESOLUTION = 8  # ~0.7km area per hex

def fetch_bangalore_food_data():
    print("Fetching data from OpenStreetMap (Overpass API)...")

    # Query for restaurants, cafes, and fast_food
    overpass_url = "http://overpass-api.de/api/interpreter"
    overpass_query = f"""
    [out:json][timeout:25];
    (
      node["amenity"~"restaurant|cafe|fast_food"]({BBOX});
    );
    out body;
    """

    response = requests.get(overpass_url, params={'data': overpass_query})
    if response.status_code != 200:
        print(f"Error: {response.status_code}")
        print(response.text)
        return []
    data = response.json()

    restaurants = []

    for element in data.get('elements', []):
        lat = element.get('lat')
        lng = element.get('lon')
        name = element.get('tags', {}).get('name', 'Unknown Eatery')

        if lat and lng:
            # Generate H3 Index for this location
            h3_index = h3.latlng_to_cell(lat, lng, H3_RESOLUTION)

            restaurants.append({
                "id": element.get('id'),
                "name": name,
                "lat": lat,
                "lng": lng,
                "h3_index": h3_index,
                "type": element.get('tags', {}).get('amenity')
            })

    print(f"Successfully fetched {len(restaurants)} food places.")
    return restaurants

def create_spatial_index(restaurants):
    """
    Creates a mapping of { hex_id: [list_of_restaurants] }
    This allows O(1) lookup for restaurants inside a specific hexagon.
    """
    spatial_index = {}
    for r in restaurants:
        h_id = r['h3_index']
        if h_id not in spatial_index:
            spatial_index[h_id] = []
        spatial_index[h_id].append(r)
    return spatial_index

if __name__ == "__main__":
    # 1. Fetch
    raw_data = fetch_bangalore_food_data()

    # 2. Index
    s_index = create_spatial_index(raw_data)

    # 3. Save for the API to use
    os.makedirs('data', exist_ok=True)
    with open('data/restaurants.json', 'w') as f:
        json.dump(raw_data, f)

    with open('data/spatial_index.json', 'w') as f:
        json.dump(s_index, f)

    print("Indexing complete. Data saved to /data folder.")