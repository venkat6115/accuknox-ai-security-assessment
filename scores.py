"""Serve fictional data over loopback HTTP and consume it in a single run."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from statistics import mean
from threading import Thread
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from books import fetch


class ScoresAPI(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/scores":
            self.send_error(404)
            return
        body = self.server.dataset
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def get_scores():
    with HTTPServer(("127.0.0.1", 0), ScoresAPI) as server:
        server.dataset = Path("data/scores.json").read_bytes()
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            return fetch(f"http://127.0.0.1:{server.server_port}/scores")
        finally:
            server.shutdown()
            worker.join()


def analyze(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list")
    names, values = [], []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Expected student objects")
        name, score = row.get("name"), row.get("score")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Missing student name")
        if type(score) not in (int, float) or not 0 <= score <= 100:
            raise ValueError("Scores must be numbers from 0 to 100")
        names.append(name.strip())
        values.append(score)
    return names, values, mean(values)


def plot(names, values, average):
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    bars = ax.bar(range(len(names)), values, tick_label=names, color="#14766e", width=.6)
    ax.bar_label(bars, padding=3)
    ax.axhline(average, color="#b54417", linestyle="--", label=f"Mean {average:.1f}")
    ax.set(ylim=(0, 115), ylabel="Points out of 100", title="Student test scores  /  Sample class")
    ax.legend(loc="upper left", frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    Path("output").mkdir(exist_ok=True)
    fig.savefig("output/scores.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    try:
        names, values, average = analyze(get_scores())
        print(f"Mean {average:.2f} | Low {min(values)} | High {max(values)} | output/scores.png")
        plot(names, values, average)
    except (ValueError, OSError) as error:
        raise SystemExit(f"Score analysis failed: {error}") from error
