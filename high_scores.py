import requests

from consts import FIREBASE_DB_URL

DB = FIREBASE_DB_URL.rstrip("/")


def scores_url(map_name):
    return f"{DB}/high_scores/{map_name}.json"


def submit_score(map_name, initials, score):
    '''Save a score to Firebase. Returns True if it worked.'''
    new_entry = {"initials": initials, "score": score}

    try:
        response = requests.post(
            scores_url(map_name), json=new_entry, timeout=10)
        response.raise_for_status()
    except requests.RequestException as error:
        print("Could not save score:", error)
        return False

    return True


def get_score_value(entry):
    '''The score from initials'''
    return entry[1]


def get_top_scores(map_name, count=10):
    '''Return the best 10 scores sorted'''
    try:
        response = requests.get(scores_url(map_name), timeout=10)
        saved_scores = response.json()
    except (requests.RequestException, ValueError) as error:
        print("Could not get scores:", error)
        return []

    
    if not saved_scores:
        return []

    entries = []
    for saved in saved_scores.values():
        if not isinstance(saved, dict):
            continue
        initials = saved.get("initials", "???")
        score = int(saved.get("score", 0))
        entries.append((initials, score))

    entries.sort(key=get_score_value, reverse=True)
    return entries[:count]
