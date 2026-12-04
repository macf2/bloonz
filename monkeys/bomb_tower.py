import arcade
from pyglet.math import Vec2

from monkeys.monkey import IMonkey
from monkeys.upgrades import Upgrade
from projectiles.bomb import BombProjectile


def bigger_bombs_upgrade(monkey):
    monkey.blast_radius *= 1.5


def bomb_range_upgrade(monkey):
    monkey.target_range += 20


class BombTower(IMonkey):
    UPGRADES = [Upgrade("Bigger Bombs", 650, bigger_bombs_upgrade),
                Upgrade("Extra Range Bombs", 250, bomb_range_upgrade)]

    def __init__(self, position):
        super().__init__(position, ':assets:/monkeys/bomb.png')
        self.cost = 900
        self.radius = 10
        self.target_range = 120
        self.reload_time = 1.375
        self.blast_radius = 50

    def update(self, dt, bloons, projectiles):
        self.cooldown -= dt

        if 0.0 < self.cooldown:
            return

        # MF: TODO: add more than target closest, also make a common method for this in IMonkey
        closest = arcade.get_closest_sprite(self, bloons)
        
        if closest is None:
            return
        bloon, distance = closest

        in_range = distance <= self.target_range
        if in_range:
            direction = Vec2(*bloon.position) - Vec2(*self.position)
            projectiles.append(BombProjectile(self, direction))
            self.cooldown = self.reload_time
