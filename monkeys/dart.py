from monkeys.monkey import IMonkey
from projectiles.dart import DartProjectile

from monkeys.upgrades import Upgrade


def range_upgrade(monkey):
    monkey.target_range += 25
    monkey.projectile_distance += 25


def pierce_upgrade(monkey):
    monkey.pierce += 1


class DartMonkey(IMonkey):
    """
        MF: Obligatory pylint class docstring
        Isnt it obvious what this does?
    """
    UPGRADES = [Upgrade("Piercing Darts", 210, pierce_upgrade),
                Upgrade("Long Range Darts", 100, range_upgrade)]

    def __init__(self, position):
        super().__init__(position, ':assets:/monkeys/dart.png')
        self.cost = 250
        self.collision_radius = 10

    def fire(self, target, projectiles):
        projectiles.append(DartProjectile(self, self.direction_to(target)))
