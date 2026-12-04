from pathlib import Path


# MF: Main game

GAME_WINDOW_WIDTH = 960
GAME_WINDOW_HEIGHT = 540
GAME_WINDOW_TITLE = "Bloonz"

# MF: Projectiles die once they travel this far (the window's diagonal),
# so they always get cleaned up no matter where they were shot from
PROJECTILE_MAX_DISTANCE = (GAME_WINDOW_WIDTH ** 2 + GAME_WINDOW_HEIGHT ** 2) ** 0.5



# MF: Firebase
FIREBASE_DB_URL = "https://bloonz-default-rtdb.firebaseio.com/"
MAPS_DIR = Path("assets/maps")


MONKEY_SELL_RATE = 0.75


# MF: Track
TRACK_CLOSEST_POINT_STEP = 0.05
TRACK_DRAW_STEP = 0.01

# MF: TODO: Rather than having half baked paths exist and checking if they are half made,
# just dont create the path object until there are 4 points
TRACK_MIN_NODES = 4

