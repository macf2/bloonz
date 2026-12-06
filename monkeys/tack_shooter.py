import math

from pyglet.math import Vec2

from monkeys.monkey import IMonkey
from monkeys.upgrades import Upgrade
from projectiles.tack import TackProjectile


def faster_shooting_upgrade(monkey):
    monkey.time_between_shots -= 0.38


def tack_range_upgrade(monkey):
    monkey.target_range += 10
    monkey.projectile_distance += 10
    monkey.tack_size *= 1.3


class TackShooter(IMonkey):
    """
        MF: Obligatory pylint class docstring
        Isnt it obvious what this does?
    """
    UPGRADES = [Upgrade("Faster Shooting", 250, faster_shooting_upgrade),
                Upgrade("Extra Range Tacks", 150, tack_range_upgrade)]

    rotates_to_target = False

    def __init__(self, position):
        super().__init__(position, ":assets:/monkeys/tack.png")
        self.cost = 325
        self.collision_radius = 10
        self.target_range = 75
        self.projectile_distance = 80
        self.darts_per_shot = 8
        self.time_between_shots = 1.375
        # Multiplier on the size of the tacks it fires
        self.tack_size = 1.0

    def fire(self, target, projectiles):
        for i in range(self.darts_per_shot):
            rad = math.radians(i * 360 / self.darts_per_shot)
            direction = Vec2(math.sin(rad), math.cos(rad))
            projectiles.append(TackProjectile(self, direction))
