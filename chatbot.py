import datetime
import random
import os
import time
import difflib

# --stores all factory details--
FACTORY_DATA = {
    "machines": {
        "CNC-01": {"status": "Operational", "power": "2.4kW", "temp": "45°C", "job": "Titanium Brackets", "health": 95, "uptime": 120},
        "CNC-02": {"status": "Operational", "power": "2.1kW", "temp": "42°C", "job": "Titanium Brackets", "health": 98, "uptime": 240},
        "ROB-07": {"status": "Maintenance Mode", "power": "0.5kW", "temp": "30°C", "job": "Offline", "health": 20, "uptime": 0},
        "ROB-08": {"status": "Operational", "power": "3.5kW", "temp": "55°C", "job": "Auto-Assembly", "health": 85, "uptime": 310},
        "LSR-03": {"status": "Operational", "power": "5.1kW", "temp": "85°C", "job": "Precision Cutting", "health": 90, "uptime": 145},
        "PKG-02": {"status": "Idle", "power": "0.1kW", "temp": "22°C", "job": "Awaiting batch", "health": 99, "uptime": 5}
    },
    "production": {
        "lines": {
            "Line-A": {"units_today": 1250, "target_units": 1500, "status": "Active"},
            "Line-B": {"units_today": 452, "target_units": 500, "status": "Active"},
            "Line-C": {"units_today": 0, "target_units": 800, "status": "Offline"}
        }
    },
    "shipping": {
        "outbound_trucks": 4,
        "pending_shipments": 12,
        "next_dispatch": "16:00 Logistics Hub"
    },
    "staff": {
        "shift": "Shift-A",
        "supervisors": ["Elena Vance (Assembly)", "Mark Chen (Maintenance)", "Sarah Jenkins (QC)"],
        "active_workers": 112,
        "maintenance_crew": "Standby (4 Available)",
        "incidents_today": 0
    },
    "inventory": {
        "Aluminum_Sheets": {"stock": 1400, "max": 2000, "unit": "kg"},
        "Steel_Bolts": {"stock": 150, "max": 5000, "unit": "boxes"},
        "Coolant_Liters": {"stock": 850, "max": 1000, "unit": "L"},
        "Microchips": {"stock": 12, "max": 500, "unit": "units"}
    },
    "financials": {
        "budget_limit": 50000,
        "spent_so_far": 24100,
        "revenue_gen": 48500,
        "maintenance_costs": 1200
    },
    "quality": {
        "batches_passed": 41,
        "batches_failed": 2,
        "defect_rate": 2.4,  # Percent
        "scrap_material": "45kg"
    },
    "energy": {
        "total_draw": 13.6,  # kW
        "grid_status": "Stable",
        "renewable_mix": 45,  # Percent
        "battery_reserves": 95  # Percent
    },
    "safety": {
        "iso_9001": "Certified",
        "iso_14001": "Certified",
        "iso_45001": "Certified",
        "last_audit": "2026-03-15",
        "next_audit": "2026-06-15",
        "incidents_ytd": 2,
        "near_misses": 5,
        "safety_score": 96.4,
        "fire_suppression": "Active",
        "emergency_exits": "All Clear",
        "ppe_compliance": 98.5
    },
    "work_orders": [
        {"id": "WO-1041", "machine": "ROB-07", "type": "Corrective", "priority": "High", "status": "In Progress", "assigned": "Mark Chen", "created": "2026-05-01"},
        {"id": "WO-1042", "machine": "CNC-01", "type": "Preventive", "priority": "Medium", "status": "Scheduled", "assigned": "Team-B", "created": "2026-05-02"},
        {"id": "WO-1043", "machine": "LSR-03", "type": "Inspection", "priority": "Low", "status": "Open", "assigned": "Unassigned", "created": "2026-05-02"},
    ],
    "environment": {
        "air_quality_index": 42,
        "noise_level_db": 78,
        "humidity": 45,
        "ambient_temp": 24,
        "co2_ppm": 410,
        "dust_particles": "Low",
        "waste_recycled": 82,
        "water_usage": 1250,
        "carbon_footprint": 3.2
    },
    "maintenance_history": [
        {"date": "2026-04-28", "machine": "CNC-01", "type": "Preventive", "duration": "2h", "cost": 450},
        {"date": "2026-04-25", "machine": "ROB-07", "type": "Corrective", "duration": "6h", "cost": 1800},
        {"date": "2026-04-20", "machine": "LSR-03", "type": "Calibration", "duration": "1h", "cost": 200},
        {"date": "2026-04-15", "machine": "PKG-02", "type": "Preventive", "duration": "1.5h", "cost": 300},
    ],
    "supply_chain": {
        "suppliers": {
            "MetalCorp Inc.": {"material": "Aluminum Sheets", "lead_time": "3 days", "rating": 4.8, "status": "Active"},
            "BoltWorks Ltd.": {"material": "Steel Bolts", "lead_time": "5 days", "rating": 4.2, "status": "Active"},
            "CoolTech": {"material": "Coolant", "lead_time": "2 days", "rating": 4.9, "status": "Active"},
            "ChipSource": {"material": "Microchips", "lead_time": "7 days", "rating": 4.5, "status": "Delayed"},
        },
        "pending_orders": 3,
        "avg_lead_time": "4.25 days"
    },
    "kpis": {
        "oee": 84.2,
        "mtbf_hours": 320,
        "mttr_hours": 2.5,
        "takt_time_sec": 48,
        "cycle_time_sec": 42,
        "yield_rate": 97.6,
        "on_time_delivery": 94.8,
        "capacity_utilization": 78.5
    },
    "logs": []
}


# --- Visuals & Output Formatting ---
class Colors:
    HEADER = "\033[95m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    WARNING = "\033[93m"
    FAIL = "\033[91m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def get_timestamp():
    return f"{Colors.CYAN}[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]{Colors.ENDC}"


def print_separator(char="═", length=85, color=Colors.BLUE):
    print(f"{color}{char * length}{Colors.ENDC}")


def progress_bar(current, total, length=20, reverse_colors=False, pad_to=0):
    """Generates an ASCII progress bar. reverse_colors=True makes low values green."""
    if total <= 0:
        return "[Error_Div_Zero]"

    percent = max(0.0, min(1.0, current / total))
    filled = int(length * percent)
    bar = "█" * filled + "░" * (length - filled)

    color = Colors.GREEN
    if not reverse_colors:
        if percent < 0.3:
            color = Colors.FAIL
        elif percent < 0.7:
            color = Colors.WARNING
    else:
        if percent > 0.9:
            color = Colors.FAIL
        elif percent > 0.75:
            color = Colors.WARNING

    raw_str = f"[{bar}] {int(percent * 100)}%"
    if pad_to > 0:
        raw_str = f"{raw_str:<{pad_to}}"
    return f"{color}{raw_str}{Colors.ENDC}"


# --- Authentications & Boot ---
def boot_sequence():
    """Simulates an enterprise boot sequence to add professionalism."""
    clear_screen()
    print(f"{Colors.HEADER}Initializing Nexus Manufacturing NLI Backend...{Colors.ENDC}")
    time.sleep(0.5)
    phases = [
        "Allocating memory for Neural Language Core Model [OK]",
        "Handshaking with Factory Floor IoT Sensors [OK]",
        "Integrating ERP Financial Modules [OK]",
        "Mounting Quality Control (QC) Visual Scanners [OK]",
        "Decrypting Telemetry Databases (SHA-256) [OK]",
    ]
    for phase in phases:
        print(f"[*] {phase}")
        time.sleep(random.uniform(0.1, 0.3))

    print(f"\n{Colors.GREEN}All master nodes Online.{Colors.ENDC}")
    time.sleep(0.5)
    clear_screen()


def show_header():
    print(
        f"""{Colors.HEADER}{Colors.BOLD}
    ███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗    ████████╗ ██████╗
    ████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝    ╚══██╔══╝██╔═══██╗
    ██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗       ██║   ██║   ██║
    ██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║       ██║   ██║   ██║
    ██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║       ██║   ╚██████╔╝
    ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝       ╚═╝    ╚═════╝
    {Colors.ENDC}
    {Colors.BLUE}NEXUS INFRASTRUCTURE OPERATING SYSTEM - TERMINAL INTERFACE v6.0.0-ENTERPRISE{Colors.ENDC}
    """
    )


# --- Simulation Logic Layer ---
def create_audit_log(action):
    """Writes interactions to a local audit log file for persistent telemetry tracking."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] ACTION: {action}"
    FACTORY_DATA["logs"].append(log_entry)
    try:
        with open("audit_log.txt", "a", encoding="utf-8") as f:
            f.write(log_entry + "\n")
    except OSError:
        pass


def simulate_realtime_decay():
    """Simulates active factory dynamics across multiple fields."""
    # Production tracking & Revenue increase
    for _, data in FACTORY_DATA["production"]["lines"].items():
        if data["status"] == "Active" and data["units_today"] < data["target_units"]:
            inc = random.randint(3, 20)
            data["units_today"] += inc
            FACTORY_DATA["financials"]["revenue_gen"] += (inc * 45)  # 45$ rev per unit
            if data["units_today"] > data["target_units"]:
                data["units_today"] = data["target_units"]

    # Health/Temp decay
    for _, data in FACTORY_DATA["machines"].items():
        if data["status"] == "Operational":
            # Slow down health decay
            data["health"] = max(0, data["health"] - random.uniform(0.02, 0.15))
            data["uptime"] += 1  # 1 min per tick
            temp_val = int(data["temp"].replace("°C", ""))
            
            # Slow down temp rise and cap it at 95 degrees so it doesn't run infinitely
            if temp_val < 95:
                temp_val += random.choice([0, 0, 1]) # Only rises occasionally
            
            data["temp"] = f"{temp_val}°C"

    # Energy fluctuation
    FACTORY_DATA["energy"]["total_draw"] = round(random.uniform(12.0, 16.5), 1)


# --- Output Presentation Layer ---
def show_status(specific_target=None):
    print(f"\n{get_timestamp()} {Colors.BOLD}[MACHINE STATE & DIAGNOSTICS]{Colors.ENDC}")
    print_separator("=")
    print(f"{'MACHINE ID':10} | {'STATE':18} | {'HEALTH':20} | {'TEMP':6} | {'CURRENT JOB'}")
    print_separator("-")

    for m_id, details in FACTORY_DATA["machines"].items():
        if specific_target and specific_target not in m_id.lower():
            continue
        state = details["status"]
        state_color = Colors.GREEN if state == "Operational" else Colors.WARNING if state == "Idle" else Colors.FAIL
        health_bar = progress_bar(details["health"], 100, length=10, pad_to=20)
        temp_val = int(details["temp"].replace("°C", ""))
        temp_color = Colors.FAIL if temp_val > 75 else Colors.WARNING if temp_val > 55 else Colors.GREEN
        print(
            f"{Colors.BOLD}{m_id:10}{Colors.ENDC} | {state_color}{state:18}{Colors.ENDC} | "
            f"{health_bar} | {temp_color}{details['temp']:6}{Colors.ENDC} | {details['job']}"
        )
    print_separator("=")


def show_production():
    print(f"\n{get_timestamp()} {Colors.BOLD}[PRODUCTION TELEMETRY REPORT]{Colors.ENDC}")
    print_separator("=")
    total_produced = 0
    total_target = 0
    for line, data in FACTORY_DATA["production"]["lines"].items():
        status_c = Colors.GREEN if data["status"] == "Active" else Colors.FAIL
        bar = progress_bar(data["units_today"], data["target_units"], length=25)
        print(f"[{status_c}{line}{Colors.ENDC}] {bar} - {data['units_today']}/{data['target_units']} Units")
        total_produced += data["units_today"]
        total_target += data["target_units"]
    print_separator("-")
    print(f"{Colors.BOLD}FACTORY TOTAL:{Colors.ENDC} {progress_bar(total_produced, total_target, length=40)}")
    print_separator("=")


def show_inventory():
    print(f"\n{get_timestamp()} {Colors.BOLD}[WAREHOUSE LOGISTICS]{Colors.ENDC}")
    print_separator("=")
    print(f"{'MATERIAL':20} | {'STOCK LEVEL':24} | {'STATUS'}")
    print_separator("-")
    for item, data in FACTORY_DATA["inventory"].items():
        bar = progress_bar(data["stock"], data["max"], length=15, pad_to=24)
        clean_name = item.replace("_", " ")
        status = "Good"
        if data["stock"] / data["max"] < 0.2:
            status = "CRITICAL - REORDER"
        status_c = Colors.FAIL if "CRITICAL" in status else Colors.GREEN
        print(f"{clean_name:20} | {bar} | {status_c}{status}{Colors.ENDC}")
    print_separator("=")


def show_predictive_ai():
    print(f"\n{get_timestamp()} {Colors.HEADER}[AI PREDICTIVE MAINTENANCE ENGINE]{Colors.ENDC}")
    print_separator("=")
    for m_id, data in FACTORY_DATA["machines"].items():
        if data["status"] != "Operational":
            continue
        temp_val = int(data["temp"].replace("°C", ""))
        fail_prob = min(max(((100 - data["health"]) * 1.5) + (temp_val * 0.5), 0), 100)
        prob_color = Colors.FAIL if fail_prob > 60 else Colors.WARNING if fail_prob > 30 else Colors.GREEN
        print(f"[{m_id}] Algorithmic Failure Risk: {prob_color}{fail_prob:.1f}%{Colors.ENDC} (Uptime: {data['uptime']} min)")
    print_separator("=")


def show_shipping():
    print(f"\n{get_timestamp()} {Colors.BOLD}[LOGISTICS & FREIGHT]{Colors.ENDC}")
    print_separator("-")
    ship = FACTORY_DATA["shipping"]
    print(f"Active Outbound Trucks : {ship['outbound_trucks']}")
    print(f"Pallets Awaiting Queue : {ship['pending_shipments']}")
    print(f"Next Fleet Dispatch    : {ship['next_dispatch']}")
    print_separator("-")


def show_financials():
    print(f"\n{get_timestamp()} {Colors.BOLD}[ERP FINANCIAL DASHBOARD]{Colors.ENDC}")
    print_separator("=")
    fin = FACTORY_DATA["financials"]
    spend_bar = progress_bar(fin["spent_so_far"], fin["budget_limit"], length=25, reverse_colors=True)

    print(f"Daily Operating Budget : ${fin['budget_limit']:,.2f}")
    print(f"Budget Consumption     : {spend_bar} (${fin['spent_so_far']:,.2f})")
    print(f"Maintenance Overheads  : ${fin['maintenance_costs']:,.2f}")
    print(f"Est. Revenue Generated : {Colors.GREEN}+${fin['revenue_gen']:,.2f}{Colors.ENDC}")

    net = fin["revenue_gen"] - fin["spent_so_far"] - fin["maintenance_costs"]
    net_color = Colors.GREEN if net > 0 else Colors.FAIL
    print_separator("-")
    print(f"{Colors.BOLD}NET OPERATING PROFIT   : {net_color}${net:,.2f}{Colors.ENDC}")
    print_separator("=")


def show_quality():
    print(f"\n{get_timestamp()} {Colors.BOLD}[QUALITY CONTROL (QC) METRICS]{Colors.ENDC}")
    print_separator("-")
    qc = FACTORY_DATA["quality"]
    def_rate = qc["defect_rate"]
    def_color = Colors.FAIL if def_rate > 5.0 else Colors.WARNING if def_rate > 2.0 else Colors.GREEN

    print(f"Batches Passed QC  : {Colors.GREEN}{qc['batches_passed']}{Colors.ENDC}")
    print(f"Batches Failed QC  : {Colors.FAIL}{qc['batches_failed']}{Colors.ENDC}")
    print(f"Avg Defect Rate    : {def_color}{def_rate}%{Colors.ENDC}")
    print(f"Total Daily Scrap  : {Colors.WARNING}{qc['scrap_material']}{Colors.ENDC}")
    print(f"Lead QC Inspector  : {FACTORY_DATA['staff']['supervisors'][2]}")
    print_separator("-")


def show_energy():
    print(f"\n{get_timestamp()} {Colors.BOLD}[POWER GRID & ENERGY CONSUMPTION]{Colors.ENDC}")
    print_separator("-")
    en = FACTORY_DATA["energy"]
    draw = en["total_draw"]
    draw_color = Colors.FAIL if draw > 16.0 else Colors.GREEN

    print(f"Active Factory Draw : {draw_color}{draw} kW{Colors.ENDC}")
    print(f"Renewable Power Mix : {Colors.CYAN}{en['renewable_mix']}%{Colors.ENDC} (Solar/Wind)")
    bat_bar = progress_bar(en["battery_reserves"], 100, length=20)
    print(f"Backup Battery Cell : {bat_bar}")
    print(f"External Grid Status: {en['grid_status']}")
    print_separator("-")


def show_staff():
    print(f"\n{get_timestamp()} {Colors.BOLD}[PERSONNEL MANAGEMENT]{Colors.ENDC}")
    print_separator("-")
    staff = FACTORY_DATA["staff"]
    print(f"Active Shift       : {staff['shift']}")
    print(f"Active Workers     : {staff['active_workers']}")
    print(
        f"Safety Incidents   : "
        f"{Colors.FAIL if staff['incidents_today'] > 0 else Colors.GREEN}{staff['incidents_today']}{Colors.ENDC}"
    )
    print(f"Maintenance Crew   : {staff['maintenance_crew']}")
    print("Supervisors On-Duty:")
    for sup in staff["supervisors"]:
        print(f"  - {sup}")
    print_separator("-")


def show_safety():
    print(f"\n{get_timestamp()} {Colors.BOLD}[SAFETY & COMPLIANCE DASHBOARD]{Colors.ENDC}")
    print_separator("=")
    s = FACTORY_DATA["safety"]
    iso_c = Colors.GREEN
    print(f"ISO 9001  (Quality)     : {iso_c}{s['iso_9001']}{Colors.ENDC}")
    print(f"ISO 14001 (Environment) : {iso_c}{s['iso_14001']}{Colors.ENDC}")
    print(f"ISO 45001 (Safety)      : {iso_c}{s['iso_45001']}{Colors.ENDC}")
    print_separator("-")
    score_c = Colors.GREEN if s["safety_score"] >= 90 else Colors.WARNING
    print(f"Safety Score            : {score_c}{s['safety_score']}%{Colors.ENDC}")
    print(f"PPE Compliance          : {Colors.GREEN}{s['ppe_compliance']}%{Colors.ENDC}")
    inc_c = Colors.GREEN if s["incidents_ytd"] == 0 else Colors.WARNING
    print(f"Incidents (YTD)         : {inc_c}{s['incidents_ytd']}{Colors.ENDC}")
    print(f"Near Misses (YTD)       : {Colors.WARNING}{s['near_misses']}{Colors.ENDC}")
    print(f"Fire Suppression        : {Colors.GREEN}{s['fire_suppression']}{Colors.ENDC}")
    print(f"Emergency Exits         : {Colors.GREEN}{s['emergency_exits']}{Colors.ENDC}")
    print(f"Last Audit              : {s['last_audit']}")
    print(f"Next Audit              : {s['next_audit']}")
    print_separator("=")


def show_work_orders():
    print(f"\n{get_timestamp()} {Colors.BOLD}[WORK ORDER MANAGEMENT]{Colors.ENDC}")
    print_separator("=")
    print(f"{'WO-ID':10} | {'MACHINE':8} | {'TYPE':12} | {'PRIORITY':8} | {'STATUS':12} | {'ASSIGNED'}")
    print_separator("-")
    for wo in FACTORY_DATA["work_orders"]:
        pri_c = Colors.FAIL if wo["priority"] == "High" else Colors.WARNING if wo["priority"] == "Medium" else Colors.GREEN
        st_c = Colors.CYAN if wo["status"] == "In Progress" else Colors.WARNING if wo["status"] == "Scheduled" else Colors.GREEN
        print(f"{wo['id']:10} | {wo['machine']:8} | {wo['type']:12} | {pri_c}{wo['priority']:8}{Colors.ENDC} | {st_c}{wo['status']:12}{Colors.ENDC} | {wo['assigned']}")
    print_separator("=")
    print(f"{Colors.BOLD}Total Active Work Orders: {len(FACTORY_DATA['work_orders'])}{Colors.ENDC}")
    print_separator("=")


def show_environment():
    print(f"\n{get_timestamp()} {Colors.BOLD}[ENVIRONMENTAL MONITORING]{Colors.ENDC}")
    print_separator("=")
    env = FACTORY_DATA["environment"]
    aqi_c = Colors.GREEN if env["air_quality_index"] < 50 else Colors.WARNING
    noise_c = Colors.GREEN if env["noise_level_db"] < 85 else Colors.FAIL
    print(f"Air Quality Index (AQI) : {aqi_c}{env['air_quality_index']} (Good){Colors.ENDC}")
    print(f"Noise Level             : {noise_c}{env['noise_level_db']} dB{Colors.ENDC}")
    print(f"Humidity                : {env['humidity']}%")
    print(f"Ambient Temperature     : {env['ambient_temp']}C")
    print(f"CO2 Concentration       : {env['co2_ppm']} ppm")
    print(f"Dust Particles          : {Colors.GREEN}{env['dust_particles']}{Colors.ENDC}")
    print_separator("-")
    print(f"Waste Recycled          : {Colors.GREEN}{env['waste_recycled']}%{Colors.ENDC}")
    print(f"Water Usage Today       : {env['water_usage']} L")
    print(f"Carbon Footprint        : {env['carbon_footprint']} tons CO2/day")
    print_separator("=")


def show_maintenance_history():
    print(f"\n{get_timestamp()} {Colors.BOLD}[MAINTENANCE HISTORY LOG]{Colors.ENDC}")
    print_separator("=")
    print(f"{'DATE':12} | {'MACHINE':8} | {'TYPE':12} | {'DURATION':10} | {'COST'}")
    print_separator("-")
    total_cost = 0
    for rec in FACTORY_DATA["maintenance_history"]:
        print(f"{rec['date']:12} | {rec['machine']:8} | {rec['type']:12} | {rec['duration']:10} | ${rec['cost']:,.2f}")
        total_cost += rec["cost"]
    print_separator("-")
    print(f"{Colors.BOLD}Total Maintenance Spend: {Colors.WARNING}${total_cost:,.2f}{Colors.ENDC}")
    print_separator("=")


def show_supply_chain():
    print(f"\n{get_timestamp()} {Colors.BOLD}[SUPPLY CHAIN & PROCUREMENT]{Colors.ENDC}")
    print_separator("=")
    print(f"{'SUPPLIER':18} | {'MATERIAL':18} | {'LEAD TIME':10} | {'RATING':6} | {'STATUS'}")
    print_separator("-")
    for name, info in FACTORY_DATA["supply_chain"]["suppliers"].items():
        st_c = Colors.GREEN if info["status"] == "Active" else Colors.FAIL
        print(f"{name:18} | {info['material']:18} | {info['lead_time']:10} | {info['rating']}/5.0 | {st_c}{info['status']}{Colors.ENDC}")
    sc = FACTORY_DATA["supply_chain"]
    print_separator("-")
    print(f"Pending Purchase Orders : {sc['pending_orders']}")
    print(f"Avg Supplier Lead Time  : {sc['avg_lead_time']}")
    print_separator("=")


def show_kpis():
    print(f"\n{get_timestamp()} {Colors.HEADER}[FACTORY KPI DASHBOARD]{Colors.ENDC}")
    print_separator("=")
    k = FACTORY_DATA["kpis"]
    oee_c = Colors.GREEN if k["oee"] >= 85 else Colors.WARNING if k["oee"] >= 65 else Colors.FAIL
    print(f"  OEE (Overall Equipment Effectiveness) : {oee_c}{k['oee']}%{Colors.ENDC}  {'[World-Class]' if k['oee'] >= 85 else '[Target: 85%]'}")
    print(f"  MTBF (Mean Time Between Failures)     : {Colors.CYAN}{k['mtbf_hours']} hrs{Colors.ENDC}")
    print(f"  MTTR (Mean Time To Repair)             : {Colors.CYAN}{k['mttr_hours']} hrs{Colors.ENDC}")
    print(f"  Takt Time                              : {Colors.CYAN}{k['takt_time_sec']} sec{Colors.ENDC}")
    print(f"  Cycle Time                             : {Colors.CYAN}{k['cycle_time_sec']} sec{Colors.ENDC}")
    yield_c = Colors.GREEN if k["yield_rate"] >= 95 else Colors.WARNING
    print(f"  First-Pass Yield Rate                  : {yield_c}{k['yield_rate']}%{Colors.ENDC}")
    otd_c = Colors.GREEN if k["on_time_delivery"] >= 95 else Colors.WARNING
    print(f"  On-Time Delivery Rate                  : {otd_c}{k['on_time_delivery']}%{Colors.ENDC}")
    cap_bar = progress_bar(k["capacity_utilization"], 100, length=20)
    print(f"  Capacity Utilization                   : {cap_bar}")
    print_separator("=")


def show_overview():
    """Quick factory overview — all key metrics at a glance."""
    print(f"\n{get_timestamp()} {Colors.HEADER}{Colors.BOLD}[NEXUS FACTORY — EXECUTIVE OVERVIEW]{Colors.ENDC}")
    print_separator("=")
    # Machines
    total_m = len(FACTORY_DATA["machines"])
    online = sum(1 for m in FACTORY_DATA["machines"].values() if m["status"] == "Operational")
    print(f"  Machines Online       : {Colors.GREEN}{online}/{total_m}{Colors.ENDC}")
    # Production
    total_u = sum(l["units_today"] for l in FACTORY_DATA["production"]["lines"].values())
    total_t = sum(l["target_units"] for l in FACTORY_DATA["production"]["lines"].values())
    prod_bar = progress_bar(total_u, total_t, length=15)
    print(f"  Production Progress   : {prod_bar} ({total_u}/{total_t})")
    # Financials
    fin = FACTORY_DATA["financials"]
    net = fin["revenue_gen"] - fin["spent_so_far"] - fin["maintenance_costs"]
    net_c = Colors.GREEN if net > 0 else Colors.FAIL
    print(f"  Net Profit            : {net_c}${net:,.2f}{Colors.ENDC}")
    # Energy
    print(f"  Power Draw            : {FACTORY_DATA['energy']['total_draw']} kW")
    # Safety
    print(f"  Safety Score          : {Colors.GREEN}{FACTORY_DATA['safety']['safety_score']}%{Colors.ENDC}")
    # OEE
    print(f"  OEE                   : {Colors.CYAN}{FACTORY_DATA['kpis']['oee']}%{Colors.ENDC}")
    # Alerts
    low_stock = sum(1 for i in FACTORY_DATA["inventory"].values() if i["stock"] / i["max"] < 0.25)
    if low_stock:
        print(f"  {Colors.FAIL}[!] {low_stock} inventory item(s) critically low{Colors.ENDC}")
    print_separator("=")


def execute_action(intent, user_input):
    if intent == "dispatch":
        print(f"\n{get_timestamp()} {Colors.CYAN}[MAINTENANCE DISPATCH PROTOCOL]{Colors.ENDC}")
        target = next((key for key in FACTORY_DATA["machines"].keys() if key.lower() in user_input), None)
        if target:
            FACTORY_DATA["machines"][target]["status"] = "Maintenance Mode"
            FACTORY_DATA["machines"][target]["health"] = 100
            FACTORY_DATA["machines"][target]["temp"] = "25°C"
            FACTORY_DATA["machines"][target]["uptime"] = 0
            FACTORY_DATA["financials"]["maintenance_costs"] += random.randint(250, 800)
            print(f"Maintenance Crew dispatched to {Colors.BOLD}{target}{Colors.ENDC}.")
            create_audit_log(f"Dispatched MT to {target}")
        else:
            print("Error: Machine ID not identified in string. E.g. 'dispatch maintenance to CNC-01'.")

    elif intent == "order":
        print(f"\n{get_timestamp()} {Colors.CYAN}[PROCUREMENT API]{Colors.ENDC}")
        target_material = next(
            (
                key for key in FACTORY_DATA["inventory"].keys()
                if key.split("_")[0].lower() in user_input or key.split("_")[-1].lower() in user_input
            ),
            None
        )
        if target_material:
            max_val = FACTORY_DATA["inventory"][target_material]["max"]
            FACTORY_DATA["inventory"][target_material]["stock"] = max_val
            unit = FACTORY_DATA["inventory"][target_material]["unit"]
            FACTORY_DATA["financials"]["spent_so_far"] += random.randint(1500, 4500)
            print(f"Purchase order executed for {Colors.BOLD}{target_material}{Colors.ENDC}. Stock replenished [{max_val} {unit}].")
            create_audit_log(f"Ordered: {target_material}")
        else:
            print("Material not found in inventory catalog.")

    elif intent == "restart":
        print(f"\n{get_timestamp()} {Colors.CYAN}[SYSTEM REBOOT PROTOCOL]{Colors.ENDC}")
        target = next((key for key in FACTORY_DATA["machines"].keys() if key.lower() in user_input), None)
        if target:
            m = FACTORY_DATA["machines"][target]
            if m["status"] != "Operational":
                m["status"] = "Operational"
                m["uptime"] = 0
                m["health"] = min(100, m["health"] + 10) # Small health boost on restart
                print(f"Machine {Colors.BOLD}{target}{Colors.ENDC} has been successfully restarted.")
                create_audit_log(f"RESTART: {target}")
            else:
                print(f"Machine {Colors.BOLD}{target}{Colors.ENDC} is already Operational. Restart aborted.")
        else:
            print("Error: Machine ID not identified. E.g. 'restart CNC-01'.")


def parse_input(user_input):
    intent_map = {
        "status": ["status", "machine", "health", "diagnostics", "cnc", "rob"],
        "production": ["production", "report", "units", "line", "output", "progress"],
        "inventory": ["inventory", "stock", "warehouse", "materials", "supplies"],
        "predictive": ["predictive", "ai", "failure", "risk", "forecast"],
        "shipping": ["shipping", "freight", "trucks", "logistics"],
        "financials": ["budget", "financials", "finance", "costs", "revenue", "profit", "money", "metrics"],
        "quality": ["quality", "defects", "inspection", "scrap", "qc", "failed"],
        "energy": ["energy", "power", "grid", "electricity", "battery", "watts"],
        "staff": ["worker", "staff", "personnel", "supervisor", "crew"],
        "safety": ["safety", "compliance", "iso", "ppe", "incidents", "audit"],
        "work_orders": ["work", "orders", "wo", "ticket", "tickets"],
        "environment": ["environment", "environmental", "air", "noise", "humidity", "carbon", "waste", "emission"],
        "maint_history": ["history", "log", "past", "records", "previous"],
        "supply_chain": ["supply", "chain", "supplier", "suppliers", "vendor", "procurement", "sourcing"],
        "kpis": ["kpi", "kpis", "oee", "mtbf", "mttr", "takt", "yield", "benchmark", "performance"],
        "overview": ["overview", "summary", "dashboard", "all", "everything"],
        "dispatch": ["fix", "repair", "maintenance", "dispatch"],
        "order": ["order", "buy", "purchase", "replenish"],
        "restart": ["restart", "reboot", "reset", "startup"],
    }

    words = user_input.split()
    matched_intents = set()

    for word in words:
        for intent, keywords in intent_map.items():
            if word in keywords:
                matched_intents.add(intent)
                continue
            matches = difflib.get_close_matches(word, keywords, n=1, cutoff=0.75)
            if matches:
                matched_intents.add(intent)

    if not matched_intents:
        if "clear" in user_input or "cls" in user_input:
            show_header()
        elif "help" in user_input or "options" in user_input or "commands" in user_input:
            print(f"\n{get_timestamp()} {Colors.BOLD}[NEXUS INFRA-BOT — COMMAND REFERENCE]{Colors.ENDC}")
            print_separator("=")
            print(f"  {Colors.HEADER}MONITORING & DATA{Colors.ENDC}")
            print(f"    {Colors.CYAN}'status'{Colors.ENDC}          Machine state, health, temp, jobs")
            print(f"    {Colors.CYAN}'status cnc-01'{Colors.ENDC}   Single machine details")
            print(f"    {Colors.CYAN}'report'{Colors.ENDC}          Production line progress vs targets")
            print(f"    {Colors.CYAN}'inventory'{Colors.ENDC}       Material stock levels")
            print(f"    {Colors.CYAN}'shipping'{Colors.ENDC}        Logistics & freight status")
            print(f"    {Colors.CYAN}'staff'{Colors.ENDC}           Personnel, shifts, supervisors")
            print(f"    {Colors.CYAN}'energy'{Colors.ENDC}          Power draw, renewable mix, battery")
            print()
            print(f"  {Colors.HEADER}ANALYTICS & AI{Colors.ENDC}")
            print(f"    {Colors.CYAN}'predictive ai'{Colors.ENDC}   AI-based machine failure risk")
            print(f"    {Colors.CYAN}'financials'{Colors.ENDC}      Budget, revenue, net profit")
            print(f"    {Colors.CYAN}'quality'{Colors.ENDC}         QC pass/fail, defect rate, scrap")
            print(f"    {Colors.CYAN}'kpi'{Colors.ENDC}             OEE, MTBF, MTTR, Takt Time, Yield")
            print()
            print(f"  {Colors.HEADER}COMPLIANCE & ENVIRONMENT{Colors.ENDC}")
            print(f"    {Colors.CYAN}'safety'{Colors.ENDC}          ISO certifications, PPE, incidents")
            print(f"    {Colors.CYAN}'environment'{Colors.ENDC}     Air quality, noise, emissions, waste")
            print()
            print(f"  {Colors.HEADER}OPERATIONS{Colors.ENDC}")
            print(f"    {Colors.CYAN}'work orders'{Colors.ENDC}     Active WO tickets & assignments")
            print(f"    {Colors.CYAN}'history'{Colors.ENDC}         Past maintenance records & costs")
            print(f"    {Colors.CYAN}'supply chain'{Colors.ENDC}    Supplier info, lead times, ratings")
            print(f"    {Colors.CYAN}'overview'{Colors.ENDC}        Executive summary of all systems")
            print()
            print(f"  {Colors.HEADER}ACTIONS{Colors.ENDC}")
            print(f"    {Colors.CYAN}'repair CNC-01'{Colors.ENDC}   Dispatch maintenance to a machine")
            print(f"    {Colors.CYAN}'order steel'{Colors.ENDC}     Replenish inventory item")
            print(f"    {Colors.CYAN}'restart CNC-01'{Colors.ENDC}   Reboot a machine to operational state")
            print()
            print(f"  {Colors.HEADER}SYSTEM{Colors.ENDC}")
            print(f"    {Colors.CYAN}'help'{Colors.ENDC}            Show this command reference")
            print(f"    {Colors.CYAN}'clear'{Colors.ENDC}           Reset the screen")
            print(f"    {Colors.CYAN}'exit'{Colors.ENDC}            Terminate session")
            print_separator("=")
        else:
            print(f"{get_timestamp()} {Colors.FAIL}NLP Confidence Low.{Colors.ENDC} Could not parse intent. Type 'help'.")
            create_audit_log(f"FAILED PARSE: {user_input}")
            return
    else:
        # Simulate time-based change only when a valid operational intent is parsed.
        simulate_realtime_decay()

    create_audit_log(f"PARSE: '{user_input}' -> {list(matched_intents)}")

    for intent in matched_intents:
        if intent == "status":
            show_status(next((m.lower() for m in FACTORY_DATA["machines"].keys() if m.lower() in user_input), None))
        elif intent == "production":
            show_production()
        elif intent == "inventory":
            show_inventory()
        elif intent == "predictive":
            show_predictive_ai()
        elif intent == "shipping":
            show_shipping()
        elif intent == "financials":
            show_financials()
        elif intent == "quality":
            show_quality()
        elif intent == "energy":
            show_energy()
        elif intent == "staff":
            show_staff()
        elif intent == "safety":
            show_safety()
        elif intent == "work_orders":
            show_work_orders()
        elif intent == "environment":
            show_environment()
        elif intent == "maint_history":
            show_maintenance_history()
        elif intent == "supply_chain":
            show_supply_chain()
        elif intent == "kpis":
            show_kpis()
        elif intent == "overview":
            show_overview()
        elif intent in ["dispatch", "order", "restart"]:
            execute_action(intent, user_input)


def main():
    boot_sequence()
    show_header()
    print(f"RSA SecurID Authenticated. Terminal Session Active: {Colors.GREEN}Senior Admin{Colors.ENDC}.\n")
    print(f"{Colors.BOLD}CORE COMMANDS:{Colors.ENDC}")
    print(f" 1. Type {Colors.CYAN}'overview'{Colors.ENDC} for executive factory summary.")
    print(f" 2. Type {Colors.CYAN}'help'{Colors.ENDC} to list all 17 factory modules.")
    print(f" 3. Type {Colors.CYAN}'exit'{Colors.ENDC} to close the terminal.\n")
    create_audit_log("ENTERPRISE SYS_BOOT")

    while True:
        try:
            print(f"\n{Colors.BOLD}NEXUS INFRA-BOT{Colors.ENDC}# ", end="")
            user_input = input().strip().lower()
        except (KeyboardInterrupt, EOFError):
            break

        if user_input in ["exit", "quit", "logout", "shutdown"]:
            print(f"{get_timestamp()} {Colors.WARNING}Committing audit logs & Terminating shell.{Colors.ENDC}")
            create_audit_log("SYS_SHUTDOWN")
            break

        if not user_input:
            continue
        parse_input(user_input)


if __name__ == "__main__":
    main()


