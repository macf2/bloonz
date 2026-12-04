import arcade
from pyglet.math import Vec2

from consts import PROJECTILE_MAX_DISTANCE

class IProjectile(arcade.Sprite):
    '''
        MF: 
        General interface that all projectiles share
    '''
    def __init__(self, parent, direction, sprite_path):
        super().__init__(sprite_path)
        self.width = self.height = 10
        self.position = parent.position

        self.parent = parent
        self.direction = Vec2(*direction).normalize()
        self.speed = 600.0
        self.pierce_left = 1
        self.dead = False
        self.distance_traveled = 0

        # MF: This is only used for freeze and bomb
        # it is used to keep track if a projectile is in the middle of 
        # playing the exploding animation
        self.exploding = False 
        self.explode_time_left = 0.0

    def explode(self, texture, radius):
        self.exploding = True
        self.texture = texture
        self.width = self.height = radius * 2
        self.explode_time_left = 0.2

    def update(self, dt, bloons):
        if self.dead:
            return

        # MF: Dont continue updating if its exploding
        if self.exploding:
            self.explode_time_left -= dt
            if self.explode_time_left <= 0.0:
                self.dead = True
            return

        self.position += self.direction * self.speed * dt
        self.distance_traveled += self.speed * dt

        if self.is_off_screen():
            self.dead = True
            return
        if self.distance_traveled >= PROJECTILE_MAX_DISTANCE:
            self.dead = True
            return

        for bloon in arcade.check_for_collision_with_list(self, bloons):
            if bloon.dead:
                continue

            self.on_hit(bloon, bloons)

            if self.dead or self.exploding:
                return

            if self.pierce_left <= 0:
                self.dead = True
                return


    def on_hit(self, bloon, bloons):
        if not bloon.is_frozen():
            bloon.pop(self.parent)
            self.pierce_left -= 1

    def is_off_screen(self):
        window = arcade.get_window()
        on_screen = True
        on_screen &= 0 <= self.center_x <= window.width
        on_screen &= 0 <= self.center_y <= window.height
        return not on_screen
