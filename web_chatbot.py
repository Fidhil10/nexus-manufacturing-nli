"""
Nexus Manufacturing NLI — Advanced Backend v7.0
REST API + SSE Live Feed + SQLite Persistence + Alert Engine
"""

import html as html_module
import io
import json
import os
import re
import sqlite3
import threading
import time
import datetime
import queue
from contextlib import redirect_stdout

from flask import (
    Flask, render_template, request, session,
    jsonify, Response, send_from_directory,
    redirect, url_for
)

import chatbot as core

# Disable default Flask HTTP request logging spam
import logging
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

# ─── App Setup ────────────────────────────────────────────────────────
app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = "nexus-infra-bot-dev-key-v7"
app.config["TEMPLATES_AUTO_RELOAD"] = True

DB_PATH = os.path.join(os.path.dirname(__file__), "nexus.db")

# SSE subscribers
sse_clients: list[queue.Queue] = []

# ─── Database Setup ───────────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS machine_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            machine_id TEXT NOT NULL,
            health REAL,
            temp REAL,
            status TEXT,
            uptime INTEGER
        );
        CREATE TABLE IF NOT EXISTS production_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            line_id TEXT NOT NULL,
            units INTEGER,
            target INTEGER
        );
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            severity TEXT NOT NULL,
            category TEXT NOT NULL,
            machine_id TEXT,
            message TEXT NOT NULL,
            acknowledged INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            action TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS energy_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            total_draw REAL,
            renewable_mix REAL,
            battery REAL
        );
    """)
    conn.commit()
    conn.close()


init_db()

# ─── Helpers ──────────────────────────────────────────────────────────

@app.after_request
def no_cache(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


_ANSI_STYLE = {
    "95": "color:#c678dd",
    "94": "color:#61afef",
    "96": "color:#56b6c2",
    "92": "color:#98c379",
    "93": "color:#e5c07b",
    "91": "color:#e06c75",
    "1":  "font-weight:bold",
}


def ansi_to_html(text: str) -> str:
    """Convert ANSI escape sequences to HTML <span> tags."""
    text = html_module.escape(text)
    parts = re.split(r"(\x1b\[[0-9;]*m)", text)
    result = []
    open_spans = 0
    for part in parts:
        if part.startswith("\x1b[") and part.endswith("m"):
            code = part[2:-1]
            for c in code.split(";"):
                if c in ("0", ""):
                    result.append("</span>" * open_spans)
                    open_spans = 0
                elif c in _ANSI_STYLE:
                    result.append(f'<span style="{_ANSI_STYLE[c]}">')
                    open_spans += 1
        else:
            result.append(part)
    result.append("</span>" * open_spans)
    return "".join(result)


def now_iso():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def parse_temp(temp_str):
    """Extract numeric temperature from string like '45°C'."""
    return int(re.sub(r"[^\d]", "", str(temp_str)))


# ─── Alert Engine ─────────────────────────────────────────────────────

def check_and_generate_alerts():
    """Scan factory state and generate alerts for critical conditions."""
    alerts = []
    now = now_iso()

    for m_id, data in core.FACTORY_DATA["machines"].items():
        if data["status"] != "Operational":
            continue

        # Health critical
        if data["health"] < 30:
            alerts.append({
                "ts": now,
                "severity": "critical",
                "category": "health",
                "machine_id": m_id,
                "message": f"{m_id} health critically low at {data['health']:.1f}% — immediate maintenance required"
            })
        elif data["health"] < 60:
            alerts.append({
                "ts": now,
                "severity": "warning",
                "category": "health",
                "machine_id": m_id,
                "message": f"{m_id} health degraded to {data['health']:.1f}% — schedule maintenance soon"
            })

        # Temperature
        temp_val = parse_temp(data["temp"])
        if temp_val > 90:
            alerts.append({
                "ts": now,
                "severity": "critical",
                "category": "temperature",
                "machine_id": m_id,
                "message": f"{m_id} overheating at {temp_val}°C — exceeds safe operating limit"
            })
        elif temp_val > 70:
            alerts.append({
                "ts": now,
                "severity": "warning",
                "category": "temperature",
                "machine_id": m_id,
                "message": f"{m_id} running hot at {temp_val}°C — monitor closely"
            })

    # Inventory alerts
    for item, data in core.FACTORY_DATA["inventory"].items():
        ratio = data["stock"] / data["max"]
        clean_name = item.replace("_", " ")
        if ratio < 0.1:
            alerts.append({
                "ts": now,
                "severity": "critical",
                "category": "inventory",
                "machine_id": None,
                "message": f"{clean_name} stock critically low at {data['stock']}/{data['max']} {data['unit']} — REORDER IMMEDIATELY"
            })
        elif ratio < 0.25:
            alerts.append({
                "ts": now,
                "severity": "warning",
                "category": "inventory",
                "machine_id": None,
                "message": f"{clean_name} stock low at {data['stock']}/{data['max']} {data['unit']}"
            })

    # Energy alert
    if core.FACTORY_DATA["energy"]["total_draw"] > 15.5:
        alerts.append({
            "ts": now,
            "severity": "warning",
            "category": "energy",
            "machine_id": None,
            "message": f"Power draw elevated at {core.FACTORY_DATA['energy']['total_draw']} kW — approaching grid capacity"
        })

    # Store alerts in DB (avoid duplicates within 60 seconds)
    conn = get_db()
    for alert in alerts:
        existing = conn.execute(
            "SELECT id FROM alerts WHERE machine_id IS ? AND category=? AND ts > datetime(?, '-60 seconds')",
            (alert["machine_id"], alert["category"], alert["ts"])
        ).fetchone()
        if not existing:
            conn.execute(
                "INSERT INTO alerts (ts, severity, category, machine_id, message) VALUES (?, ?, ?, ?, ?)",
                (alert["ts"], alert["severity"], alert["category"], alert["machine_id"], alert["message"])
            )
    conn.commit()
    conn.close()
    return alerts


# ─── Data Snapshot Engine ─────────────────────────────────────────────

def record_snapshot():
    """Store current factory state to database for historical tracking."""
    conn = get_db()
    now = now_iso()

    for m_id, data in core.FACTORY_DATA["machines"].items():
        conn.execute(
            "INSERT INTO machine_history (ts, machine_id, health, temp, status, uptime) VALUES (?, ?, ?, ?, ?, ?)",
            (now, m_id, data["health"], parse_temp(data["temp"]), data["status"], data["uptime"])
        )

    for line_id, data in core.FACTORY_DATA["production"]["lines"].items():
        conn.execute(
            "INSERT INTO production_snapshots (ts, line_id, units, target) VALUES (?, ?, ?, ?)",
            (now, line_id, data["units_today"], data["target_units"])
        )

    en = core.FACTORY_DATA["energy"]
    conn.execute(
        "INSERT INTO energy_history (ts, total_draw, renewable_mix, battery) VALUES (?, ?, ?, ?)",
        (now, en["total_draw"], en["renewable_mix"], en["battery_reserves"])
    )

    conn.commit()
    conn.close()


# ─── Background Simulation Thread ─────────────────────────────────────

def background_simulation():
    """Continuously simulates factory activity and pushes updates via SSE."""
    while True:
        time.sleep(3)  # Update every 3 seconds
        core.simulate_realtime_decay()
        check_and_generate_alerts()
        record_snapshot()

        # Push SSE event
        data = json.dumps(build_dashboard_payload())
        dead = []
        for i, q in enumerate(sse_clients):
            try:
                q.put_nowait(data)
            except queue.Full:
                dead.append(i)
        for i in reversed(dead):
            sse_clients.pop(i)


sim_thread = threading.Thread(target=background_simulation, daemon=True)
sim_thread.start()


# ─── API Payload Builders ─────────────────────────────────────────────

def build_dashboard_payload():
    """Build the complete dashboard JSON payload."""
    machines = {}
    for m_id, data in core.FACTORY_DATA["machines"].items():
        temp_val = parse_temp(data["temp"])
        fail_prob = 0
        if data["status"] == "Operational":
            fail_prob = min(max(((100 - data["health"]) * 1.5) + (temp_val * 0.5), 0), 100)
        machines[m_id] = {
            "status": data["status"],
            "power": data["power"],
            "temp": temp_val,
            "job": data["job"],
            "health": round(data["health"], 1),
            "uptime": data["uptime"],
            "failureRisk": round(fail_prob, 1)
        }

    production = {}
    total_units = 0
    total_target = 0
    for line_id, data in core.FACTORY_DATA["production"]["lines"].items():
        production[line_id] = {
            "units": data["units_today"],
            "target": data["target_units"],
            "status": data["status"],
            "percent": round((data["units_today"] / data["target_units"]) * 100, 1) if data["target_units"] > 0 else 0
        }
        total_units += data["units_today"]
        total_target += data["target_units"]

    inventory = {}
    for item, data in core.FACTORY_DATA["inventory"].items():
        inventory[item.replace("_", " ")] = {
            "stock": data["stock"],
            "max": data["max"],
            "unit": data["unit"],
            "percent": round((data["stock"] / data["max"]) * 100, 1)
        }

    fin = core.FACTORY_DATA["financials"]
    net = fin["revenue_gen"] - fin["spent_so_far"] - fin["maintenance_costs"]

    en = core.FACTORY_DATA["energy"]

    return {
        "timestamp": now_iso(),
        "machines": machines,
        "production": production,
        "productionTotal": {
            "units": total_units,
            "target": total_target,
            "percent": round((total_units / total_target) * 100, 1) if total_target > 0 else 0
        },
        "inventory": inventory,
        "financials": {
            "budget": fin["budget_limit"],
            "spent": fin["spent_so_far"],
            "revenue": fin["revenue_gen"],
            "maintenanceCosts": fin["maintenance_costs"],
            "netProfit": round(net, 2),
            "spentPercent": round((fin["spent_so_far"] / fin["budget_limit"]) * 100, 1)
        },
        "energy": {
            "totalDraw": en["total_draw"],
            "gridStatus": en["grid_status"],
            "renewableMix": en["renewable_mix"],
            "battery": en["battery_reserves"]
        },
        "shipping": core.FACTORY_DATA["shipping"],
        "staff": core.FACTORY_DATA["staff"],
        "quality": core.FACTORY_DATA["quality"],
        "safety": core.FACTORY_DATA.get("safety", {}),
        "kpis": core.FACTORY_DATA.get("kpis", {}),
        "work_orders": core.FACTORY_DATA.get("work_orders", []),
        "environment": core.FACTORY_DATA.get("environment", {}),
        "supply_chain": core.FACTORY_DATA.get("supply_chain", {}),
        "maintenance_history": core.FACTORY_DATA.get("maintenance_history", [])
    }


# ─── REST API Endpoints ──────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("dashboard.html")


@app.route("/api/dashboard")
def api_dashboard():
    return jsonify(build_dashboard_payload())


@app.route("/api/alerts")
def api_alerts():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM alerts ORDER BY ts DESC LIMIT 50"
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/alerts/acknowledge", methods=["POST"])
def api_acknowledge_alert():
    alert_id = request.json.get("id")
    if alert_id:
        conn = get_db()
        conn.execute("UPDATE alerts SET acknowledged=1 WHERE id=?", (alert_id,))
        conn.commit()
        conn.close()
    return jsonify({"ok": True})


@app.route("/api/history/<machine_id>")
def api_machine_history(machine_id):
    conn = get_db()
    rows = conn.execute(
        "SELECT ts, health, temp, status, uptime FROM machine_history WHERE machine_id=? ORDER BY ts DESC LIMIT 60",
        (machine_id,)
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/energy/history")
def api_energy_history():
    conn = get_db()
    rows = conn.execute(
        "SELECT ts, total_draw, renewable_mix, battery FROM energy_history ORDER BY ts DESC LIMIT 60"
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/action", methods=["POST"])
def api_action():
    """Execute dispatch/order actions via API."""
    action_type = request.json.get("type")
    target = request.json.get("target", "")

    buffer = io.StringIO()
    with redirect_stdout(buffer):
        if action_type == "dispatch":
            core.execute_action("dispatch", target.lower())
        elif action_type == "order":
            core.execute_action("order", target.lower())
        elif action_type == "restart":
            core.execute_action("restart", target.lower())
        else:
            return jsonify({"ok": False, "message": "Unknown action type"}), 400

    raw = buffer.getvalue().strip()
    raw = re.sub(r'\n{3,}', '\n\n', raw)
    output = ansi_to_html(raw).strip()

    conn = get_db()
    conn.execute("INSERT INTO audit_log (ts, action) VALUES (?, ?)",
                 (now_iso(), f"{action_type}: {target}"))
    conn.commit()
    conn.close()

    return jsonify({"ok": True, "message": output or "Action executed."})


@app.route("/api/chat", methods=["POST"])
def api_chat():
    """NLP chat endpoint — processes query through existing chatbot engine."""
    query = request.json.get("query", "").strip().lower()
    if not query:
        return jsonify({"response": "Please enter a query."})

    if query in ["exit", "quit", "logout", "shutdown"]:
        return jsonify({"response": "Session close command received."})

    buffer = io.StringIO()
    with redirect_stdout(buffer):
        core.parse_input(query)

    raw = buffer.getvalue().strip()
    raw = re.sub(r'\n{3,}', '\n\n', raw)
    output = ansi_to_html(raw).strip()

    conn = get_db()
    conn.execute("INSERT INTO audit_log (ts, action) VALUES (?, ?)",
                 (now_iso(), f"CHAT: {query}"))
    conn.commit()
    conn.close()

    return jsonify({"response": output or "No output generated."})


# ─── Server-Sent Events (SSE) ────────────────────────────────────────

@app.route("/stream")
def stream():
    """SSE endpoint for real-time data push to the browser."""
    def event_stream():
        q = queue.Queue(maxsize=10)
        sse_clients.append(q)
        try:
            while True:
                data = q.get(timeout=30)
                yield f"data: {data}\n\n"
        except queue.Empty:
            yield "data: {\"heartbeat\": true}\n\n"
        finally:
            if q in sse_clients:
                sse_clients.remove(q)

    return Response(
        event_stream(),
        content_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive"
        }
    )


# ─── Legacy chat page (kept for backward compat) ─────────────────────

@app.route("/legacy", methods=["GET", "POST"])
def legacy_chat():
    history = session.get("history")
    if not history:
        buf = io.StringIO()
        with redirect_stdout(buf):
            core.show_header()
            print(f"RSA SecurID Authenticated. Terminal Session Active: {core.Colors.GREEN}Senior Admin{core.Colors.ENDC}.\n")
        history = [{"role": "system", "text": ansi_to_html(buf.getvalue().strip())}]

    if request.method == "POST":
        query = request.form.get("query", "").strip().lower()
        if query:
            history.append({"role": "user", "text": query})
            if query in ["clear", "cls"]:
                buf2 = io.StringIO()
                with redirect_stdout(buf2):
                    core.show_header()
                history = [{"role": "system", "text": ansi_to_html(buf2.getvalue().strip())}]
            elif query in ["exit", "quit", "logout", "shutdown"]:
                history.append({"role": "bot", "text": "Committing audit logs & Terminating shell."})
            else:
                buf3 = io.StringIO()
                with redirect_stdout(buf3):
                    core.parse_input(query)
                raw = buf3.getvalue().strip()
                raw = re.sub(r'\n{3,}', '\n\n', raw)
                output = ansi_to_html(raw).strip()
                history.append({"role": "bot", "text": output or "No output generated."})

        session["history"] = history

    return render_template("index_chatbot.html", history=history)


@app.route("/legacy/reset", methods=["POST"])
def legacy_reset():
    session.pop("history", None)
    return redirect(url_for("legacy_chat"))


if __name__ == "__main__":
    import sys
    if sys.stdout.encoding != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8")
    print("\n  +========================================================+")
    print("  |  NEXUS Manufacturing NLI v7.0 -- Advanced Dashboard   |")
    print("  |  Dashboard:  http://127.0.0.1:5000                    |")
    print("  |  Legacy CLI: http://127.0.0.1:5000/legacy             |")
    print("  +========================================================+\n")
    import subprocess

    # Attempt to open Chrome directly (bypass VS Code's built-in link handling)
    def _open_chrome(url, delay=1.0):
        def _go():
            time.sleep(delay)
            try:
                # Use Windows start command to prefer Chrome if available
                subprocess.Popen(["cmd", "/c", "start", "chrome", url])
            except Exception:
                try:
                    import webbrowser
                    webbrowser.open(url)
                except Exception:
                    pass
        t = threading.Thread(target=_go, daemon=True)
        t.start()

    _open_chrome("http://127.0.0.1:5000/")

    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)
