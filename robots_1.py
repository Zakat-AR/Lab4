import math
import random

class Robot:
    def __init__(self, model, speed, energy_per_hour, charge_price, capacity):
        self.model = model
        self.speed = speed
        self.energy_per_hour = energy_per_hour
        self.charge_price = charge_price
        self.capacity = capacity
        self.battery = 100

    def calculate_time(self, distance, weather_delta=0):
        effective_speed = max(1, self.speed + weather_delta)
        return distance / effective_speed

    def charging_cost(self, hours):
        charge_units = max(0, math.ceil(hours * self.energy_per_hour / 100))
        return charge_units * self.charge_price

class FlyDrone(Robot):
    pass
class GroundDrone(Robot):
    pass
class WaterDrone(Robot):
    pass
