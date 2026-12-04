import arcade
from pyglet.math import Vec2

from monkeys.monkey import IMonkey
from projectiles.dart import DartProjectile

from monkeys.upgrades import Upgrade

def range_upgrade(monkey):
    monkey.target_range += 25
    
def pierce_upgrade(monkey):
    monkey.pierce += 1

class DartMonkey(IMonkey):
    UPGRADES = [Upgrade("Piercing Darts", 210, pierce_upgrade),
                Upgrade("Long Range Darts", 100, range_upgrade)]

    def __init__(self, position):
        super().__init__(position, ':assets:/monkeys/dart.png')
        self.cost = 250
        self.collision_radius = 10

    def update(self, dt, bloons, projectiles):
        self.time_until_next_shot -= dt

        if 0.0 < self.time_until_next_shot:
            return

        target_bloon = self.target(bloons)

        if target_bloon is not None:
            direction = Vec2(*target_bloon.position) - Vec2(*self.position)
            projectiles.append(DartProjectile(self, direction))
            self.time_until_next_shot = self.time_between_shots
            self.play_throw()
