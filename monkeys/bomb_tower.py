from monkeys.monkey import IMonkey
from monkeys.upgrades import Upgrade
from projectiles.bomb import BombProjectile


def bigger_bombs_upgrade(monkey):
    monkey.blast_radius *= 1.5


def bomb_range_upgrade(monkey):
    monkey.target_range += 20
    monkey.projectile_distance += 20


class BombTower(IMonkey):
    """
        MF: Obligatory pylint class docstring
        Isnt it obvious what this does?
    """
    UPGRADES = [Upgrade("Bigger Bombs", 650, bigger_bombs_upgrade),
                Upgrade("Extra Range Bombs", 250, bomb_range_upgrade)]

    def __init__(self, position):
        super().__init__(position, ':assets:/monkeys/bomb.png')
        self.cost = 900
        self.radius = 10
        self.target_range = 120
        self.projectile_distance = 198
        self.time_between_shots = 1.375
        self.blast_radius = 50

    def fire(self, target, projectiles):
        projectiles.append(BombProjectile(self, self.direction_to(target)))
