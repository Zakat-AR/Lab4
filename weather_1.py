import random
from logs_1 import logger_weather

WEATHER_EFFECTS = {
    "Файний вітер": {"water": 5, "ground": 0, "air": 10},
    "Безвітряна погода": {"water": 0, "ground": 0, "air": 0},
    "Зустрічний вітер": {"water": -5, "ground": 0, "air": -10},
    "Штиль": {"water": 0, "ground": 0, "air": 0},
    "Ураган": {"water": -10, "ground": -10, "air": -10},
    "Прилив": {"water": 10, "ground": 0, "air": 0},
    "Дощ": {"water": 0, "ground": 0, "air": -5},
    "Сонячна погода": {"water": 0, "ground": 5, "air": 0},
    "Ожеледиця": {"water": 0, "ground": 10, "air": 0},
}

class Weather:
    def __init__(self, days_of_existing=1):
        self.days_of_existing = days_of_existing

    def Random_Weather(self, rng=None):
        # Повертаємо значення, а не лише записуємо його в лог.
        rng = rng or random
        name = rng.choice(list(WEATHER_EFFECTS))
        effects = WEATHER_EFFECTS[name].copy()
        logger_weather.info("%s | вплив на швидкість: %s", name, effects)
        return {"name": name, "effects": effects}
