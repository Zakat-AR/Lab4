import math
import random
from boss_1 import Boss
from client_1 import Client
from graph_v6_1 import build_graph, shortest_path
from robots_1 import FlyDrone, GroundDrone, WaterDrone
from storage_1 import Storage
from weather_1 import Weather
from worker_1 import Worker
from logs_1 import logger_simulation

DRONE_CONFIG = {
    "Повітряні": (FlyDrone, "AR", 50, 5, 75, 20, "Їжа", "air"),
    "Наземні": (GroundDrone, "ARB", 30, 7.5, 50, 25, "Меблі", "ground"),
    "Водні": (WaterDrone, "ARC", 45, 10, 30, 30, "Матеріали", "water"),
}

def run_simulation(days, city_count, min_roads, max_roads, start_city, seed=None):
    if not 1 <= days <= 60:
        raise ValueError("Кількість днів має бути від 1 до 60.")
    rng = random.Random(seed)
    graph = build_graph(city_count, min_roads, max_roads, rng)
    if not 0 <= start_city < city_count:
        raise ValueError("Початкове місто не входить до графа.")

    boss = Boss(rng)
    workers = [Worker(rng=rng) for _ in range(rng.randint(1,5))]
    fleet = {}
    for group, (cls, prefix, speed, energy, price, capacity, _, _) in DRONE_CONFIG.items():
        fleet[group] = [cls(f"{prefix}-{rng.randint(101,127)}", speed, energy, price, capacity)
                        for _ in range(rng.randint(1,5))]
    storage = Storage()
    daily, all_clients, all_assignments = [], [], []
    totals = {"clients":0,"goods_kg":0,"earned":0.0,"charging":0.0,"repairs":0.0,
              "successful":0,"failed":0,"deliveries":0}
    cumulative_goods = {"Їжа":0,"Матеріали":0,"Меблі":0}

    for day in range(1, days+1):
        weather = Weather().Random_Weather(rng)
        negotiation = boss.deal(day-1, rng)
        storage.replenish(negotiation["supply_change"], rng)
        boss.random_mood(rng)

        client_groups = {"Їжа":[],"Матеріали":[],"Меблі":[]}
        for kind in client_groups:
            for i in range(rng.randint(1,5)):
                target = rng.randrange(city_count)
                if target == start_city and city_count > 1:
                    target = (target + 1) % city_count
                distance, path = shortest_path(graph, start_city, target)
                if distance is None:
                    distance, path = 0, [start_city]
                weight = rng.randint(1,150 if kind != "Меблі" else 125)
                space = rng.randint(1,75) if kind == "Матеріали" else 0
                client = Client(f"D{day}-{kind}-{i+1}", kind, weight, distance, space)
                client.route = path
                client_groups[kind].append(client)

        day_assignments = []
        day_metrics = {"clients":0,"goods_kg":0,"earned":0.0,"charging":0.0,
                       "repairs":0.0,"successful":0,"failed":0,"deliveries":0}
        for group, (cls, prefix, speed, energy, price, capacity, kind, weather_key) in DRONE_CONFIG.items():
            clients = client_groups[kind]
            drones = fleet[group]
            for index, client in enumerate(clients):
                drone = drones[index % len(drones)]
                # Кількість рейсів округлюється вгору, щоб не губити залишок вантажу.
                weight_trips = math.ceil(client.product_weight / drone.capacity)
                space_trips = math.ceil(client.space / 40) if kind == "Матеріали" else 0
                trips = max(1, weight_trips, space_trips)
                hours = drone.calculate_time(client.distance_to_client, weather["effects"][weather_key]) * trips
                charge_cost = drone.charging_cost(hours)
                success = hours <= 4
                if kind == "Їжа":
                    shelf_life = rng.randint(2,10)
                    success = success and shelf_life > hours
                elif kind == "Меблі":
                    damaged = rng.randint(1,100) == 5
                    success = success and not damaged
                    if damaged:
                        client.status = "Пошкоджено під час доставки"
                client.assigned_drone = drone.model
                client.deliveries = trips
                client.status = "Доставлено вчасно" if success else (client.status if "Пошкоджено" in client.status else "Доставка невдала")
                client.earned = client.price if success else (-150 if "Пошкоджено" in client.status else 0)
                day_metrics["clients"] += 1
                day_metrics["goods_kg"] += client.product_weight
                day_metrics["deliveries"] += trips
                day_metrics["charging"] += charge_cost
                day_metrics["earned"] += client.earned - charge_cost
                day_metrics["successful"] += int(success)
                day_metrics["failed"] += int(not success)
                assignment = {"group":group,"drone":drone.model,"client_id":client.id,
                              "client_type":kind,"weight_kg":client.product_weight,
                              "distance":client.distance_to_client,"route":client.route,
                              "trips":trips,"hours":round(hours,2),"charging_cost":round(charge_cost,2),
                              "status":client.status,"earned":client.earned}
                day_assignments.append(assignment)
                all_assignments.append({"day":day,**assignment})
                all_clients.append({"day":day,"id":client.id,"type":kind,"weight_kg":client.product_weight,
                                    "distance":client.distance_to_client,"space":client.space,
                                    "status":client.status,"assigned_drone":drone.model,
                                    "deliveries":trips,"earned":client.earned,"route":client.route})
                cumulative_goods[kind] += client.product_weight

            # Поповнення запасів і витрати на нестачу товару.
            shortage_cost = storage.consume(kind, sum(c.product_weight for c in clients))
            day_metrics["repairs"] += 0
            day_metrics["earned"] -= shortage_cost

        # Поломки й ремонт: окремо рахуємо всі три типи флоту.
        broken = sum(1 for drones in fleet.values() for _ in drones if rng.randint(1,10) % 4 == 0)
        repair_cost = broken * 250
        day_metrics["repairs"] += repair_cost
        if workers:
            per_worker = math.ceil(broken / len(workers))
            for worker in workers:
                worker.repair(per_worker, rng)
                worker.repaired += 0
        lost = [w for w in workers if w.may_leave(rng)]
        for worker in lost:
            workers.remove(worker)
        for _ in lost:
            workers.append(Worker(rng=rng))

        for key in totals:
            totals[key] += day_metrics[key]
        day_metrics["earned"] = round(day_metrics["earned"],2)
        day_metrics["charging"] = round(day_metrics["charging"],2)
        day_metrics["repairs"] = round(day_metrics["repairs"],2)
        daily.append({"day":day,"weather":weather,"boss_mood":boss.mood,
                      "negotiations":dict(boss.negotiations),
                      "clients":{k:[{"id":c.id,"type":c.kind,"weight_kg":c.product_weight,
                                     "distance":c.distance_to_client,"space":c.space,
                                     "status":c.status,"assigned_drone":c.assigned_drone,
                                     "deliveries":c.deliveries,"earned":c.earned,"route":c.route}
                                    for c in v] for k,v in client_groups.items()},
                      "assignments":day_assignments,"metrics":day_metrics,
                      "workers":[{"name":w.name,"salary":w.salary,"status":w.status,"repaired":w.repaired} for w in workers],
                      "broken_drones":broken})
        logger_simulation.info("День %s: %s", day, day_metrics)

    totals["earned"] = round(totals["earned"],2)
    totals["charging"] = round(totals["charging"],2)
    totals["repairs"] = round(totals["repairs"],2)
    return {
        "settings":{"days":days,"city_count":city_count,"min_roads":min_roads,
                    "max_roads":max_roads,"start_city":start_city,"seed":seed},
        "graph":{"nodes":graph["nodes"],"edges":graph["edges"]},
        "start_city_name":graph["nodes"][start_city]["name"],
        "daily":daily,"clients":all_clients,"assignments":all_assignments,
        "totals":totals,"goods_by_group":cumulative_goods,
        "boss":{"name":boss.name,"worktime":boss.worktime,"hobby":boss.hobby,
                "mood":boss.mood,"bonus":boss.bonus,"negotiations":boss.negotiations},
        "workers":[{"name":w.name,"salary":w.salary,"status":w.status,"repaired":w.repaired} for w in workers],
        "fleet":{group:[{"model":d.model,"speed":d.speed,"capacity":d.capacity,
                         "charge_price":d.charge_price} for d in drones] for group,drones in fleet.items()}
    }
