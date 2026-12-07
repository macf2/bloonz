import base64
import json

import requests

from consts import FIREBASE_DB_URL, MAPS_DIR

DB = FIREBASE_DB_URL.rstrip("/")

def get_map_list():
    try:
        return requests.get(f"{DB}/map_list.json", timeout=10).json() or {}
    except requests.RequestException as error:
        print("Could not get maps:", error)
        return {}


def download_map(name):
    data = requests.get(f"{DB}/maps/{name}.json", timeout=10).json()

    folder = MAPS_DIR / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "background.jpg").write_bytes(base64.b64decode(data["image"]))
    (folder / "track.json").write_text(json.dumps({"points": data["points"]}))
    (folder / "map_info.json").write_text(json.dumps(data["map_info"], indent=4))
    return folder


def upload_map_to_firebase(folder, name):
    image = next(folder.glob("background.*"), None)
    if image is None:
        print("No background image in", folder)
        return

    points = json.loads((folder / "track.json").read_text())["points"]

    map_info = json.loads((folder / "map_info.json").read_text())

    requests.put(f"{DB}/maps/{name}.json", timeout=10, json={
        "points": points,
        "image": base64.b64encode(image.read_bytes()).decode(),
        "map_info": map_info,
    }).raise_for_status()

    requests.put(f"{DB}/map_list/{name}.json",
                 timeout=10, json=True).raise_for_status()
