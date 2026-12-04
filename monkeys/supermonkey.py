import arcade
from pyglet.math import Vec2

from monkeys.monkey import IMonkey
from monkeys.upgrades import Upgrade
from projectiles.dart import DartProjectile


def epic_range_upgrade(monkey):
    monkey.target_range += 100


class SuperMonkey(IMonkey):
    UPGRADES = [Upgrade("Epic Range", 2400, epic_range_upgrade)]

    def __init__(self, position):
        super().__init__(position, ':assets:/monkeys/super.png')
        self.cost = 4000
        self.radius = 20
        self.target_range = 140
        self.reload_time = .05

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
            projectiles.append(DartProjectile(self, direction))
            self.cooldown = self.reload_time
