from enum import Enum, auto

import arcade
import math

from consts import MONKEY_SELL_RATE
from textures import load_frames


class MonkeyTargetMode(Enum):
    '''
        MF: 
        Hold options for when the monkey is targeting 
        the first, closest, strongest, or last
        bloon in its radius
    '''
    FIRST = auto(),
    CLOSE = auto(),
    STRONG = auto(),
    LAST = auto()


class IMonkey(arcade.Sprite):
    '''
        MF: 
        General interface that all the monkeys share
    '''
    UPGRADES = []

    def __init__(self, position, sprite_path):
        super().__init__()

        frames = load_frames(sprite_path)
        self.idle_texture = frames[0]
        # MF: -1 here so that the tack shooter automatically gets no throwing frame
        self.throw_texture = frames[-1]
        self.texture = self.idle_texture
        # MF: Set after the texture, since assigning a texture resets the size
        self.width = self.height = 48

        self.throw_animation_length = 0.15
        self.throw_animation_left = 0.0
        self.position = position
        self.cost = 0
        self.collision_radius = 10
        self.target_range = 100.0
        self.time_between_shots = 2.5 / 3.0
        self.time_until_next_shot = 0.0
        self.pop_count = 0
        self.targeting_mode = MonkeyTargetMode.CLOSE

        self.purchased_upgrades = set()
        # Nico: pierce as a monkey stat rather than projectile stat so it can be upgraded
        self.pierce = 1

    def sell_value(self):
        spent = self.cost + \
            sum(upgrade.cost for upgrade in self.purchased_upgrades)
        return int(spent * MONKEY_SELL_RATE)

    def update(self, dt, bloons, projectiles):
        pass

    def play_throw(self):
        # MF: Switches texture to throwing texture
        self.texture = self.throw_texture
        self.width = self.height = 48
        self.throw_animation_left = self.throw_animation_length

    def update_animation(self, delta_time):
        # MF: counts down until throwing animation is done, then sets the texture back
        if self.throw_animation_left > 0.0:
            self.throw_animation_left -= delta_time
            if self.throw_animation_left <= 0.0:
                self.texture = self.idle_texture
                self.width = self.height = 48

    def look_at_bloon(self, bloon):
        x_diff = bloon.center_x - self.center_x
        y_diff = bloon.center_y - self.center_y
        angle_rad = math.atan2(y_diff, x_diff)
        # MF: FIXME: THis is jank, we have to add 90 here because the assets are drawn
        # facing up, but the math wants them facing right
        self.angle = -math.degrees(angle_rad) + 90

    def target(self, bloons):

        # MF: Get  the closest bloon
        closestResult = arcade.get_closest_sprite(self, bloons)
        if closestResult is None:
            # MF: If there are no bloons, we cant target anything
            return None

        closestBloon, closestDistance = closestResult

        # MF: If the closest bloon is outside of our radius
        # it doesn't matter what targeting mode we are on
        if self.target_range < closestDistance:
            return None

        # MF: If we happen to be on closest, just return this
        if self.targeting_mode == MonkeyTargetMode.CLOSE:
            self.look_at_bloon(closestBloon)
            return closestBloon

        # MF: We are not on closest targeting, but, there are bloons in our radius

        first_t = -100000
        first = None

        last_t = 1000000
        last = None

        strongest_rbe = 0
        strongest = None

        # MF: Loop through all bloons (there are very few, so it doesnt matter)
        # find the first, strongest, and last bloon in our radius
        for bloon in bloons:
            distance = (bloon.position - self.position).length()
            t = bloon.track_distance
            rbe = bloon.rbe

            if self.target_range < distance:
                continue

            if first_t < t:
                first_t = t
                first = bloon

            if t < last_t:
                last_t = t
                last = bloon

            if strongest_rbe < rbe:
                strongest_rbe = rbe
                strongest = bloon

        # MF: return the proper canidate depending on target mode
        match self.targeting_mode:
            case MonkeyTargetMode.STRONG:
                self.look_at_bloon(strongest)
                return strongest
            case MonkeyTargetMode.FIRST:
                self.look_at_bloon(first)
                return first
            case MonkeyTargetMode.LAST:
                self.look_at_bloon(last)
                return last
