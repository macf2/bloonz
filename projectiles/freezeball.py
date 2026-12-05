from projectiles.projectile import IProjectile
from sprite_utils import load_frames


class FreezeProjectile(IProjectile):
    """
        MF: Projectile that the ice monkey shoots
    """
    def __init__(self, parent, direction):
        frames = load_frames(":assets:/projectiles/freeze_orb.png")
        self.regular_texture = frames[0]
        self.explosion_texture = frames[1]

        super().__init__(parent, direction, self.regular_texture)
        self.scale = .075
        self.speed = 165
        self.pierce_left = 1
        self.blast_radius = parent.blast_radius
        self.max_targets = 20
        self.freeze_time = parent.freeze_time

    def on_hit(self, bloon, bloons):
        hits = 0
        for target in bloons:
            if hits < self.max_targets:
                distance = (self.center_x - target.center_x) ** 2 + \
                    (self.center_y - target.center_y) ** 2
                if distance <= self.blast_radius ** 2:
                    target.apply_freeze(self.freeze_time)
                    hits += 1
        self.explode(self.explosion_texture, self.blast_radius)
