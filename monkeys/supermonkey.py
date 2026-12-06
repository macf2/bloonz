from monkeys.monkey import IMonkey
from monkeys.upgrades import Upgrade
from projectiles.dart import DartProjectile


def epic_range_upgrade(monkey):
    monkey.target_range += 100
    monkey.projectile_distance += 100


class SuperMonkey(IMonkey):
    """
        MF: Obligatory pylint class docstring
        Isnt it obvious what this does?
    """
    UPGRADES = [Upgrade("Epic Range", 2400, epic_range_upgrade)]

    def __init__(self, position):
        super().__init__(position, ':assets:/monkeys/super.png')
        self.cost = 4000
        self.radius = 20
        self.target_range = 140
        self.projectile_distance = 400
        self.time_between_shots = .05

    def fire(self, target, projectiles):
        projectiles.append(DartProjectile(self, self.direction_to(target)))
