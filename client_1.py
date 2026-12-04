class Client:
    def __init__(self, client_id, kind, weight, distance, space=0):
        self.id = client_id
        self.kind = kind
        self.product_weight = weight
        self.distance_to_client = distance
        self.space = space
        self.price = distance * (10 if kind == "Меблі" else 15) + weight * (25 if kind == "Меблі" else 20)
        self.status = "Очікує доставки"
        self.assigned_drone = None
        self.deliveries = 0
        self.earned = 0
