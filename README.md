# Nexus Manufacturing NLI

## Overview

Nexus Manufacturing NLI (Natural Language Interface) is an intelligent manufacturing infrastructure monitoring and analytics platform that enables users to interact with production systems using natural language commands. The system combines real-time monitoring, KPI visualization, alert management, analytics dashboards, and chatbot-driven interactions to simplify manufacturing operations.

## Features

* Natural Language Interface for manufacturing systems
* Interactive chatbot for operational queries
* Real-time monitoring dashboard
* Manufacturing KPI visualization
* Alert and notification management
* Analytics and reporting system
* Production telemetry tracking
* SQLite database integration
* Web-based user interface
* Command-based operational control

## Technology Stack

### Backend

* Python
* Flask
* SQLite

### Frontend

* HTML5
* CSS3
* JavaScript

### Additional Technologies

* Server-Sent Events (SSE)
* Natural Language Processing (NLP)
* Real-Time Monitoring

## Project Structure

```text
nexus-manufacturing-nli/
│
├── chatbot.py
├── web_chatbot.py
├── COMMANDS.md
│
├── templates/
│   ├── dashboard.html
│   └── index_chatbot.html
│
├── static/
│   └── css/
│       └── dashboard.css
│
├── REPORTS/
│   ├── FINAL_REPORT.pdf
│   ├── HIGH_LEVEL_DESIGN.pdf
│   ├── LOW_LEVEL_DESIGN.pdf
│   ├── output1.png
│   ├── output2.png
│   └── output3.png
│
└── README.md
```

## Installation

### Clone Repository

```bash
git clone https://github.com/Fidhil10/nexus-manufacturing-nli.git
cd nexus-manufacturing-nli
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install flask
```

### Run Application

```bash
python web_chatbot.py
```

Open your browser and navigate to:

```text
http://127.0.0.1:5000
```

## Supported Commands

The system supports operational commands related to:

* Production Monitoring
* Equipment Status
* KPI Analysis
* Alert Management
* Manufacturing Analytics
* Resource Tracking
* System Health Monitoring

Refer to `COMMANDS.md` for the complete command reference.

## Reports and Documentation

The project includes:

* Final Project Report
* High Level Design (HLD)
* Low Level Design (LLD)
* System Output Screenshots

These documents are available in the `REPORTS` directory.

## Future Enhancements

* AI-powered predictive maintenance
* Advanced NLP models
* Machine learning analytics
* IoT device integration
* Cloud deployment support
* Mobile application support
* Voice-based interaction

## Author

**Fidhil K C**

B.Tech Computer Science and Engineering

## License

This project is developed for educational and research purposes.
