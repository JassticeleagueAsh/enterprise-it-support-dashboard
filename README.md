# Enterprise IT Support Dashboard

A full-stack Django-based IT Service Management (ITSM) system designed to simulate a real-world enterprise support environment.

This project demonstrates advanced backend logic, automation, and analytics commonly used in IT support roles, including Microsoft 365, device management, identity systems, and security operations.

---

## Overview

The Enterprise IT Support Dashboard is a production-style ticketing system with intelligent automation and real-time insights.

It includes:

- Ticket creation and lifecycle management
- Automated ticket assignment based on category
- SLA tracking with live countdown timers
- Data visualization dashboards (similar to Power BI)
- AI Copilot for troubleshooting recommendations

---

## Features

### Core Functionality
- Create, update, and manage IT support tickets
- Track ticket status (Open, In Progress, Resolved, Escalated)
- Categorize issues (Microsoft 365, Identity, Devices, Security, Windows)

### Automation
- Auto-assign tickets to agents based on category:
  - m365_agent
  - identity_agent
  - device_agent
  - security_agent
  - windows_agent
  - av_agent

### SLA System
- Automatic SLA deadline calculation
- Real-time countdown timer per ticket
- SLA status:
  - On Track
  - Breaching Soon
  - Breached
  - Completed

### Dashboard Analytics
- Status distribution (Pie chart)
- Tickets by category (Bar chart)
- Tickets by agent (Workload view)

### AI Copilot
- Generates intelligent troubleshooting suggestions
- Provides:
  - Root cause analysis
  - Step-by-step resolution
  - Escalation recommendations
  - Preventative actions

---

## Tech Stack

- Backend: Django (Python)
- Frontend: HTML, CSS, JavaScript
- Database: SQLite (dev)
- Charts: Chart.js
- Deployment: Render (production ready)

---

## Project Structure


enterprise_it_support_lab/
│
├── core/
├── tickets/
│ ├── templates/
│ ├── models.py
│ ├── views.py
│ ├── urls.py
│
├── manage.py
├── requirements.txt
├── build.sh
└── Procfile


---

## How to Run Locally

### 1. Clone the repository


git clone https://github.com/YOUR_USERNAME/enterprise-it-support-dashboard.git

cd enterprise-it-support-dashboard


### 2. Create virtual environment


python -m venv venv
venv\Scripts\activate


### 3. Install dependencies


pip install -r requirements.txt


### 4. Run migrations


python manage.py migrate


### 5. Create superuser (optional)


python manage.py createsuperuser


### 6. Start server


python manage.py runserver


---

## Deployment (Render)

1. Create a new Web Service on Render
2. Connect your GitHub repository
3. Set build command:


pip install -r requirements.txt
python manage.py migrate


4. Set start command:


gunicorn core.wsgi:application


---

## Use Case

This project simulates real-world IT support workflows including:

- Microsoft 365 access issues
- Identity and authentication problems
- Device management and Intune issues
- Security incident handling
- SLA-driven support environments

---

## Author

Ashwin Jass  
GitHub: https://github.com/JassticeleagueAsh  
LinkedIn: https://www.linkedin.com/in/ashwin-jass-0aa4522aa/

---

## Summary

This system demonstrates:

- Full-stack development
- Backend automation logic
- Real-time system tracking
- Data visualization
- AI-assisted troubleshooting

It is designed to showcase skills relevant to:

- IT Support Engineering
- AI Automation Roles
- Backend Development
- Data Analysis and Reporting
