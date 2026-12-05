from projectiles.projectile import IProjectile


class TackProjectile(IProjectile):
    """
        MF: Projectile that the tack shooter shoots
    """
    def __init__(self, parent, direction):
        super().__init__(parent, direction, ":assets:/projectiles/tack.png")
        self.scale = .075 * parent.tack_size
        self.speed = 450
        self.pierce_left = 1
