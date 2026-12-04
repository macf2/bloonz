
import arcade
from pyglet.math import Vec2

from monkeys.monkey import IMonkey
from monkeys.upgrades import Upgrade
from projectiles.freezeball import FreezeProjectile


def long_freeze_upgrade(monkey):
    monkey.freeze_time += 0.5


def wide_freeze_upgrade(monkey):
    monkey.target_range += 15
    monkey.blast_radius *= 1.2


class IceMonkey(IMonkey):
    UPGRADES = [Upgrade("Long Freeze Time", 450, long_freeze_upgrade),
                Upgrade("Wide Freeze Radius", 300, wide_freeze_upgrade)]

    def __init__(self, position):
        super().__init__(position, ':assets:/monkeys/ice.png')
        self.cost = 850
        self.radius = 10
        self.target_range = 80
        self.reload_time = 2.5
        self.freeze_time = 1.25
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
            projectiles.append(FreezeProjectile(self, direction))
            self.cooldown = self.reload_time

