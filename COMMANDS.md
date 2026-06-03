# 🏭 Nexus NLI — Command Directory

This document provides a quick reference for all commands supported by the Nexus Natural Language Interface (v7.0.0-Enterprise).

### 1. Diagnostics & Actions
- **`status`** : Shows a real-time table of all factory machines (state, health, temp, job).
- **`status [machine_id]`** : Shows detailed telemetry for one specific machine (e.g., `status cnc-01`).
- **`repair [machine_id]`** : Action command to send a machine into maintenance and reset its health.
- **`restart [machine_id]`** : Action command to reboot a machine from maintenance or idle state back to operational status.

### 2. Production & Analysis
- **`report`** : Displays current production line progress vs. daily targets and line efficiency.
- **`predictive ai`** : Calculates the risk percentage of an imminent machine failure based on telemetry.
- **`kpis`** : Shows high-level manufacturing performance metrics like OEE and MTBF.

### 3. Inventory & Logistics
- **`inventory`** : Shows current raw material stock levels and highlights critically low supplies.
- **`order [item]`** : Action command to instantly replenish a specific raw material to its max capacity.
- **`shipping`** : Shows outbound freight status, active trucks, and pending shipment timelines.
- **`supply chain`** : Displays current supplier ratings, delivery lead times, and active contracts.

### 4. Business & Finance
- **`financials`** : Provides a live ledger of the total budget limit, costs, revenue, and net profit.

### 5. Staffing & Quality Control
- **`staff`** : Shows the active factory shift, worker headcount, maintenance crew, and supervisors.
- **`quality`** : Shows batches passed vs. failed, scrap material weight, and current defect rate.

### 6. Environment & Power
- **`energy`** : Shows real-time kilowatt draw, renewable energy mix %, and battery reserves.
- **`environment`** : Shows the factory's carbon footprint, local Air Quality Index (AQI), and noise levels.
- **`safety`** : Shows ISO compliance standing, year-to-date incidents, and overall safety score.

### 7. System & Interface Controls
- **`history`** : Pulls recent internal maintenance and system audit logs.
- **`help`** : Prints an in-terminal summary of all available operational modules.
- **`clear`** : Clears the terminal screen or wipes the chat history in the web interface.
- **`exit`** : Securely commits audit logs to the SQLite database and terminates the session.
