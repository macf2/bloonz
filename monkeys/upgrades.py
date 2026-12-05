class Upgrade():
    """
        MF: 
        name, cost, and callback function that applies the upgrade by changing the monkeys stats
    """
    def __init__(self, name, cost, apply):
        self.name = name
        self.cost = cost
        self.apply = apply
