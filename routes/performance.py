from flask import Blueprint, jsonify, render_template, request

from algorithms.benchmark import ALGORITHMS, BUBBLE_LIMIT, SIZES, WORKLOADS, run_benchmark
from database.db import execute

bp = Blueprint("performance", __name__)


@bp.route("/performance")
def page():
    return render_template("performance.html", sizes=SIZES, workloads=WORKLOADS,
                           algorithms=ALGORITHMS, bubble_limit=BUBBLE_LIMIT)


@bp.route("/api/benchmark", methods=["POST"])
def run():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Invalid request."), 400
    try:
        result = run_benchmark(str(data.get("workload")), str(data.get("algorithm")),
                               int(data.get("size")), int(data.get("repetitions")))
    except (TypeError, ValueError) as error:
        return jsonify(error=str(error)), 400
    if "skipped" not in result:
        execute("INSERT INTO benchmark_results (workload, algorithm, size, repetitions,"
                " build_ms, operation_ms, total_ms, memory_kb) VALUES (?,?,?,?,?,?,?,?)",
                [result[k] for k in ("workload", "algorithm", "size", "repetitions",
                                     "build_ms", "operation_ms", "total_ms", "memory_kb")])
    return jsonify(result)
