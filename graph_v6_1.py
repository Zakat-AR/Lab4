import heapq
import random
from logs_1 import logger_graph

CITY_NAMES = [
    "Вінниця","Київ","Львів","Одеса","Харків","Полтава","Черкаси","Рівне",
    "Луцьк","Житомир","Чернігів","Суми","Дніпро","Миколаїв","Тернопіль",
    "Ужгород","Кропивницький","Херсон","Запоріжжя","Івано-Франківськ",
    "Мордор","Гондор","Азерот","Стратхольм","Лаугвуг","Чигирин","Доброград"
]

def build_graph(node_count, min_roads, max_roads, rng=None):
    """Створює логічний неорієнтований граф міст і доріг."""
    rng = rng or random.Random()
    if not 2 <= node_count <= 60:
        raise ValueError("Кількість міст має бути від 2 до 60.")
    if not 0 <= min_roads <= max_roads <= node_count - 1:
        raise ValueError("Має виконуватися 0 ≤ мінімум ≤ максимум ≤ кількість міст - 1.")
    if max_roads < 2 and node_count > 2:
        raise ValueError("Для зв'язного графа з понад двома містами максимум доріг має бути не менше 2.")
    names = rng.sample(CITY_NAMES, k=min(node_count, len(CITY_NAMES)))
    while len(names) < node_count:
        names.append(f"Місто-{len(names)+1}")
    nodes = [{"id": i, "name": names[i], "degree": 0} for i in range(node_count)]
    edges, pairs = [], set()

    def add_edge(a, b):
        if a == b or (min(a,b), max(a,b)) in pairs:
            return False
        if nodes[a]["degree"] >= max_roads or nodes[b]["degree"] >= max_roads:
            return False
        pairs.add((min(a,b), max(a,b)))
        edge = {"id": len(edges), "source": a, "target": b,
                "distance": rng.randint(10, 180), "name": f"R-{len(edges)+1:03d}"}
        edges.append(edge)
        nodes[a]["degree"] += 1
        nodes[b]["degree"] += 1
        return True

    # Кільце гарантує зв'язність; далі додаємо випадкові дороги до бажаних ступенів.
    if node_count == 2:
        add_edge(0, 1)
    else:
        for i in range(node_count):
            add_edge(i, (i+1) % node_count)

    # Якщо min=max і n*min непарне, точний ступінь для всіх вершин
    # математично неможливий (сума ступенів має бути парною).
    if min_roads == max_roads and (node_count * min_roads) % 2:
        raise ValueError("Для цих параметрів неможливо надати кожному місту точну кількість доріг.")

    # Додаємо ребра між містами з найменшим ступенем, доки всі не досягнуть мінімуму.
    for _ in range(node_count * node_count):
        needy = sorted((n["id"] for n in nodes if n["degree"] < min_roads),
                       key=lambda city_id: nodes[city_id]["degree"])
        if not needy:
            break
        a = needy[0]
        candidates = [b for b in range(node_count)
                      if b != a and nodes[b]["degree"] < max_roads
                      and (min(a,b),max(a,b)) not in pairs]
        if not candidates:
            raise ValueError("Неможливо побудувати граф із заданими межами кількості доріг.")
        candidates.sort(key=lambda city_id: nodes[city_id]["degree"])
        best_degree = nodes[candidates[0]]["degree"]
        best_candidates = [b for b in candidates if nodes[b]["degree"] == best_degree]
        add_edge(a, rng.choice(best_candidates))

    # Додаємо ще випадкові дороги, не перевищуючи max_roads.
    candidates = [(a,b) for a in range(node_count) for b in range(a+1,node_count)
                  if (a,b) not in pairs]
    rng.shuffle(candidates)
    for a,b in candidates:
        if rng.random() < 0.22:
            add_edge(a,b)

    adjacency = {i: [] for i in range(node_count)}
    for edge in edges:
        adjacency[edge["source"]].append((edge["target"], edge["distance"], edge["id"]))
        adjacency[edge["target"]].append((edge["source"], edge["distance"], edge["id"]))
    for node in nodes:
        node["degree"] = len(adjacency[node["id"]])
    logger_graph.info("Створено граф: %s міст, %s доріг", node_count, len(edges))
    return {"nodes": nodes, "edges": edges, "adjacency": adjacency}

def shortest_path(graph, start, end):
    """Дейкстра: повертає відстань та послідовність індексів міст."""
    if start == end:
        return 0, [start]
    adjacency = graph["adjacency"]
    distances = {start: 0}
    previous = {}
    queue = [(0, start)]
    while queue:
        dist, node = heapq.heappop(queue)
        if dist != distances.get(node):
            continue
        if node == end:
            break
        for nxt, weight, _ in adjacency[node]:
            candidate = dist + weight
            if candidate < distances.get(nxt, float("inf")):
                distances[nxt] = candidate
                previous[nxt] = node
                heapq.heappush(queue, (candidate, nxt))
    if end not in distances:
        return None, []
    path, cur = [], end
    while cur != start:
        path.append(cur)
        cur = previous[cur]
    path.append(start)
    return distances[end], list(reversed(path))
