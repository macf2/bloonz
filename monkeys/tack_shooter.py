import math

import arcade

from monkeys.monkey import IMonkey
from monkeys.upgrades import Upgrade
from projectiles.tack import TackProjectile


def faster_shooting_upgrade(monkey):
    monkey.time_between_shots -= 0.38


def tack_range_upgrade(monkey):
    monkey.target_range += 10
    monkey.tack_size *= 1.3


class TackShooter(IMonkey):
    UPGRADES = [Upgrade("Faster Shooting", 250, faster_shooting_upgrade),
                Upgrade("Extra Range Tacks", 150, tack_range_upgrade)]

    def __init__(self, position):
        super().__init__(position, ":assets:/monkeys/tack.png") 
        self.cost = 325
        self.collision_radius = 10
        self.target_range = 75
        self.darts_per_shot = 8
        self.time_between_shots = 1.375
        # Multiplier on the size of the tacks it fires
        self.tack_size = 1.0

    def update(self, dt, bloons, projectiles):
        self.time_until_next_shot -= dt
        if 0.0 < self.time_until_next_shot:
            return

        
        closest = arcade.get_closest_sprite(self, bloons)
        
        if closest is None:
            return
        bloon, distance = closest

        in_range = distance <= self.target_range
        if in_range:
            for i in range(self.darts_per_shot):
                degree =  i * 360 / self.darts_per_shot 
                rad = math.radians(degree)
                direction = (math.sin(rad), math.cos(rad))
                projectiles.append(TackProjectile(self, direction))
            
            self.time_until_next_shot = self.time_between_shots
            self.play_throw()
        
        