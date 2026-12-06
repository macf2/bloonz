from monkeys.monkey import IMonkey
from monkeys.upgrades import Upgrade
from projectiles.freezeball import FreezeProjectile


def long_freeze_upgrade(monkey):
    monkey.freeze_time += 0.5


def wide_freeze_upgrade(monkey):
    monkey.target_range += 15
    monkey.projectile_distance += 15
    monkey.blast_radius *= 1.2


class IceMonkey(IMonkey):
    """
        MF: Obligatory pylint class docstring
        Isnt it obvious what this does?
    """
    UPGRADES = [Upgrade("Long Freeze Time", 450, long_freeze_upgrade),
                Upgrade("Wide Freeze Radius", 300, wide_freeze_upgrade)]

    def __init__(self, position):
        super().__init__(position, ':assets:/monkeys/ice.png')
        self.cost = 850
        self.radius = 10
        self.target_range = 80
        self.projectile_distance = 200
        self.time_between_shots = 2.5
        self.freeze_time = 1.25
        self.blast_radius = 50

    def fire(self, target, projectiles):
        projectiles.append(FreezeProjectile(self, self.direction_to(target)))
