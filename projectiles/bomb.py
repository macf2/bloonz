from projectiles.projectile import IProjectile
from sprite_utils import load_frames


class BombProjectile(IProjectile):
    """
        MF: Projectile that the bomb shooter shoots
    """
    def __init__(self, parent, direction):
        frames = load_frames(":assets:/projectiles/bomb.png")
        self.regular_texture = frames[0]
        self.explosion_texture = frames[1]

        super().__init__(parent, direction, self.regular_texture)
        self.scale = .125
        self.speed = 330.0
        self.pierce_left = 1
        self.blast_radius = parent.blast_radius
        self.max_targets = 20

    def on_hit(self, bloon, bloons):
        hits = 0
        for target in bloons:
            if hits < self.max_targets:
                distance = (self.center_x - target.center_x) ** 2 + \
                    (self.center_y - target.center_y) ** 2
                if distance <= self.blast_radius ** 2:
                    if not target.explosion_immune:
                        target.pop(self.parent)
                    hits += 1
        self.explode(self.explosion_texture, self.blast_radius)
