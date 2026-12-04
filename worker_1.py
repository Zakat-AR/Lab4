import random

class Worker:
    NAMES = ["Олексій","Антон","Федір","Микита","Максим","Олександр","Дмитро","Григорій","Афанасій","Вольтман"]
    def __init__(self, name=None, salary=None, rng=None):
        rng = rng or random
        self.name = name or rng.choice(self.NAMES)
        self.salary = salary or rng.choice([1500,2000,2500,3000])
        self.repaired = 0
        self.status = "Готовий працювати"

    def repair(self, drones_count, rng=None):
        rng = rng or random
        self.repaired = drones_count
        normal = rng.randint(1,10)
        if drones_count <= normal // 2:
            self.status = "Готовий працювати"
        elif drones_count <= normal * 1.5:
            self.status = "Працює неохоче"
        else:
            self.status = "Шукає привід звільнитись"
        return self.status

    def may_leave(self, rng=None):
        rng = rng or random
        return rng.randint(1,10) % 3 == 0
