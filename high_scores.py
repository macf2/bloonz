import requests

from consts import FIREBASE_DB_URL

DB = FIREBASE_DB_URL.rstrip("/")


def submit_score(map_name, initials, score):
    '''Push a score to Firebase. Returns True on success.'''
    try:
        requests.post(f"{DB}/high_scores/{map_name}.json", timeout=10,
                      json={"initials": initials, "score": score}
                      ).raise_for_status()
        return True
    except requests.RequestException as error:
        print("Could not save score:", error)
        return False


def get_top_scores(map_name, count=10):
    '''Return top 10 scores'''
    try:
        data = requests.get(
            f"{DB}/high_scores/{map_name}.json", timeout=10).json() or {}
    except (requests.RequestException, ValueError) as error:
        print("Could not get scores:", error)
        return []
    entries = [(e.get("initials", "???"), int(e.get("score", 0)))
               for e in data.values() if isinstance(e, dict)]
    entries.sort(key=lambda e: e[1], reverse=True)
    return entries[:count]
