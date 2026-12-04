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
        self.time_between_shots = .05

    def update(self, dt, bloons, projectiles):
        self.time_until_next_shot -= dt

        if 0.0 < self.time_until_next_shot:
            return

        target = self.target(bloons)
        if target:
            direction = Vec2(*target.position) - Vec2(*self.position)
            projectiles.append(DartProjectile(self, direction))
            self.time_until_next_shot = self.time_between_shots
            self.play_throw()
