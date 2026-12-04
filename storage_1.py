class Storage:
    def __init__(self):
        self.stock = {"Їжа": 0, "Матеріали": 0, "Меблі": 0}

    def replenish(self, supply_change, rng):
        for kind in self.stock:
            self.stock[kind] += max(0, rng.randint(300,600) + supply_change)

    def consume(self, kind, amount):
        available = self.stock[kind]
        supplied = min(available, amount)
        self.stock[kind] -= supplied
        shortage = amount - supplied
        return shortage * 15
