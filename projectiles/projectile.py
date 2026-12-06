import arcade

from sprite_utils import look_at, start_position_as_vec2, is_off_screen


class IProjectile(arcade.Sprite):
    '''
        MF: 
        General interface that all projectiles share
    '''

    def __init__(self, parent, direction, sprite_path):
        super().__init__(sprite_path)
        start_position_as_vec2(self)

        self.width = self.height = 10
        self.position = parent.position

        self.parent = parent

        self.direction = direction.normalize()
        # MF: Point the projectile the way it's flying
        look_at(self, (self.center_x + self.direction.x,
                       self.center_y + self.direction.y))

        self.speed = 600.0
        self.pierce_left = 1
        self.dead = False

        # Projectiles disappear after flying the distance their shooter allows
        self.max_distance = parent.projectile_distance
        self.distance_travelled = 0.0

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

        self.distance_travelled += self.speed * dt
        if self.distance_travelled >= self.max_distance:
            self.dead = True
            return

        if is_off_screen(self):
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

    def on_hit(self, bloon, _bloons):
        if not bloon.is_frozen():
            bloon.pop(self.parent)
            self.pierce_left -= 1
