from enum import Enum, auto

import arcade

from consts import MONKEY_SELL_RATE
from sprite_utils import load_frames, look_at, start_position_as_vec2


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

    # MF: Set to False for monkeys that shouldn't turn toward what they shoot (tack)
    rotates_to_target = True

    def __init__(self, position, sprite_path):
        super().__init__()
        start_position_as_vec2(self)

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
        '''
            MF:
            Shared shooting loop for every monkey: wait for the reload,
            find a target, turn toward it, fire, then play the throw frame.
            Monkeys only define fire() to say what they shoot.
        '''
        self.time_until_next_shot -= dt
        if 0.0 < self.time_until_next_shot:
            return

        target = self.target(bloons)
        if target is None:
            return

        if self.rotates_to_target:
            look_at(self, target.position)

        self.fire(target, projectiles)
        self.time_until_next_shot = self.time_between_shots
        self.play_throw()

    def fire(self, target, projectiles):
        '''
            MF:
            Every monkey must override this.
            Add whatever projectiles this monkey shoots at target.
        '''
        raise NotImplementedError

    def direction_to(self, target):
        return target.position - self.position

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
                return strongest
            case MonkeyTargetMode.FIRST:
                return first
            case MonkeyTargetMode.LAST:
                return last
