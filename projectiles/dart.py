from projectiles.projectile import IProjectile


class DartProjectile(IProjectile):
    """
        MF: Projectile that the dart and super monkey shoots
    """
    def __init__(self, parent, direction):
        super().__init__(parent, direction, ":assets:/projectiles/dart.png")
        self.scale = .075
        self.speed = 600.0
        self.pierce_left = parent.pierce
