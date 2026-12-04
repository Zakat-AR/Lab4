from flask import Flask, jsonify, render_template, request
from simulation_1 import run_simulation

app = Flask(__name__)

@app.get("/")
def page_home():
    return render_template("index.html")

@app.get("/clients")
def page_clients():
    return render_template("clients.html")

@app.get("/drones")
def page_drones():
    return render_template("drones.html")

@app.get("/management")
def page_management():
    return render_template("management.html")

@app.get("/summary")
def page_summary():
    return render_template("summary.html")

@app.get("/graph")
def page_graph():
    return render_template("graph.html")

@app.post("/api/simulate")
def api_simulate():
    data = request.get_json(silent=True) or {}
    try:
        result = run_simulation(
            days=int(data.get("days", 1)),
            city_count=int(data.get("city_count", 8)),
            min_roads=int(data.get("min_roads", 2)),
            max_roads=int(data.get("max_roads", 4)),
            start_city=int(data.get("start_city", 0)),
            seed=int(data["seed"]) if data.get("seed") not in (None, "") else None
        )
        return jsonify(result)
    except (TypeError, ValueError) as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        app.logger.exception("Simulation failed")
        return jsonify({"error":"Внутрішня помилка сервера. Перевірте консоль і logs/."}), 500

@app.get("/api/health")
def api_health():
    return jsonify({"status":"ok"})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
