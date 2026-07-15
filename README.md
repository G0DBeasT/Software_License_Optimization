# Enterprise Software License Optimization Dashboard

## 📖 Executive Summary
The Software License Optimization Dashboard is an enterprise-grade Python application built on the Dash framework. It provides a centralized, normalized interface for monitoring software inventory footprints, controlling active license assignments, conducting historical cost analyses, and forecasting future license requirements using machine learning.

This repository has been strictly architected to support dynamic data ingestion, ensuring that no software products, pricing, or models are hardcoded. It is fully prepared for integration into standard corporate ETL pipelines.

---

## 🚀 Core Capabilities
- **Automated ML Forecasting:** Utilizes Meta's `prophet` time-series forecasting model to automatically detect trends and seasonality in license usage, calculating the optimal license procurement counts for upcoming cycles.
- **Dynamic Inventory Overview:** A consolidated, normalized view of the entire corporate software footprint (e.g., SAP, Salesforce, AutoCAD).
- **Granular License Control (AG Grid):** A robust user-level management interface to track active/suspended states and days since the last login, allowing administrators to rapidly reclaim unused licenses and calculate wasted costs.
- **Data Integration Ready:** Features a clean SQLAlchemy ORM architecture designed to plug directly into existing Data Warehouses or ITSM tools (e.g., ServiceNow).

---

## 🛠 Technology Stack
- **Frontend / UI:** Dash, Dash Bootstrap Components, Dash AG Grid, Plotly.
- **Backend / API:** Dash (`use_pages=True` multi-page routing).
- **Database / ORM:** SQLAlchemy ORM (SQLite for local development; natively supports PostgreSQL / MS SQL).
- **Machine Learning:** `prophet` (Meta), `pandas`, `scikit-learn`, `numpy`.
- **Security:** `dash-auth` for Basic Authentication (Session encrypted).

---

## 📐 Architecture & Database Schema
The application strictly enforces database normalization to ensure DDL security (no dynamic table creation). The database connection is handled via `src/database.py` and relies entirely on environment variables.

### Core Relational Tables:
1. `software`: The primary software applications tracked by the system (e.g., SAP, PowerBI). Adding a row to this table automatically generates new UI tabs and ML pipelines for the application.
2. `license_usage`: Monthly snapshots of historical usage, purchased counts, and wasted costs per application.
3. `user_license`: Granular employee-level activity data (login counts, activation dates, license status).
4. `inventory_item`: A unified table for the general software inventory categorized by business units.

---

## 💻 Local Development & Testing Guide

### 1. Environment Setup
Clone the repository and initialize a Python virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configuration
Copy the environment template to create your local `.env` file:
```bash
cp .env.example .env
```

### 3. Application Execution
The application strictly uses `main.py` as its entry point. Do **not** execute files inside the `src/` directory directly.
```bash
python3 main.py
```
*Note: Upon startup, `main.py` automatically validates the database schema and initializes any missing tables via `init_db()`.*

### 4. Default Credentials (Local Access)
The dashboard is secured out-of-the-box. Access the application at `http://localhost:8050` using the following default credentials:
- **Username:** `admin`
- **Password:** `admin123`

*(Note: These can be overridden in the `.env` file via `ADMIN_USER` and `ADMIN_PASS`).*

---

## 🚢 Enterprise Data Integration & ETL Guide

This application is designed to be **fully dynamic**. The Data Engineering team is not required to write Python UI code when the company acquires new software.

To integrate this dashboard with live corporate infrastructure (e.g., ServiceNow, Microsoft SCCM, Active Directory):

1. **Connect the RDBMS**: Update the `DATABASE_URL` in the `.env` file to point to your central PostgreSQL or MS SQL Server database.
2. **Automate Data Ingestion (ETL)**: Establish a daily or weekly pipeline (via Apache Airflow, cron, or direct DB triggers) to synchronize your internal license data into the four core SQLAlchemy tables (`software`, `license_usage`, `user_license`, `inventory_item`).
3. **Dynamic Rendering**: 
   - When a new software suite is inserted into the `software` table, the dashboard will automatically generate new analytical tabs, dropdowns, and charts.
   - When new monthly data is inserted into `license_usage`, the ML script (`ml_model.py`) will automatically detect it, train a new Prophet time-series model on the fly, and project future optimal license counts.
   - The AG Grid in the License Control panel automatically populates with any granular data synced to the `user_license` table.

---

## 🔒 Security & Production Deployment

To deploy this securely within a corporate infrastructure, the DevOps/Infrastructure team must adhere to the following:

1. **WSGI Server Implementation:**
   The development server (`app.run`) is disabled when `DASH_DEBUG=False`. Use a production WSGI server (such as Gunicorn) to serve the application:
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 main:app.server
   ```
2. **Session Security:**
   Ensure the `SECRET_KEY` environment variable is securely populated in production to encrypt Dash sessions.
3. **Enterprise Authentication (SSO):**
   While Basic Authentication (`dash-auth`) is provided, enterprise environments should place this application behind an SSO proxy (e.g., NGINX with OAuth2-Proxy, Azure AD / Entra ID, Okta) and disable Basic Auth for robust security and auditing.

---

## 🧹 Repository Structure
- `assets/`: Custom CSS styling and external JavaScript (AG Grid configurations).
- `data/`: Local SQLite database storage and mock CSV datasets.
- `scripts/`: Utility scripts for data generation.
- `src/`: Core application logic.
  - `pages/`: Individual Dash pages (Analysis, Inventory, License Control, Add Data).
  - `app.py`: Main layout shell and security configurations.
  - `dashboard_factory.py`: Plotly chart generation.
  - `database.py`: SQLAlchemy ORM models.
  - `ml_model.py`: Meta Prophet prediction logic.
