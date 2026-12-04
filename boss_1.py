import random

class Boss:
    def __init__(self, rng=None):
        rng = rng or random
        self.name = rng.choice(["Макс","Степан","Олександр","Федір","Трай","Флок","Джон","Майкан"])
        self.worktime = rng.randint(1,10)
        self.hobby = rng.choice(["Шахи","Кулінарія","Програмування"])
        self.mood = "Не визначено"
        self.bonus = 0
        self.negotiations = {"status": "Переговори ще не проводились", "company": None,
                             "result": None, "supply_change": 0}

    def experience(self):
        hobby = {"Шахи": 8, "Кулінарія": -5, "Програмування": 0}[self.hobby]
        work = -7 if self.worktime <= 1 else (8 if self.worktime < 5 else 11)
        return hobby + work

    def random_mood(self, rng=None):
        rng = rng or random
        mood_bonus = {
            "У шефа гарний настрій!": 6, "Сьогодні шеф спокійний.": 4,
            "У шефа поганий настрій.": -4, "Шеф втомився від роботи.": -6,
            "Шеф втік з роботи.": -9
        }
        self.mood = rng.choice(list(mood_bonus))
        self.bonus = (self.experience() + mood_bonus[self.mood]) / 2
        return self.mood

    def deal(self, day, rng=None):
        if (day + 1) % 10 != 0:
            return self.negotiations
        rng = rng or random
        company = rng.choice(["ARTEC ROBOTICS","ZERO CAT","ALFA BETA","SAMSUNG","TESLA","XORION"])
        result, change = rng.choice([
            ("Укладена домовленість",100),
            ("Не вдалось знайти консенсус",0),
            ("Отриманий вигідний контракт",150),
            ("Непередбачувані обставини зашкодили переговорам",0),
            ("Ваша компанія отримала нового ворога",-100)
        ])
        self.negotiations = {"status":"Переговори завершено","company":company,
                             "result":result,"supply_change":change}
        return self.negotiations
