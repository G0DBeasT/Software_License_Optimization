import os

apps = [
    ("sap", "SAP"),
    ("powerbi", "Power BI"),
    ("apex", "APEX"),
    ("ibm", "IBM"),
    ("pam", "PAM")
]

for app_id, app_name in apps:
    with open(f"pages/{app_id}.py", "w") as f:
        f.write(f"""import dash
from dash import html
from dashboard_factory import create_dashboard

dash.register_page(__name__, name="{app_name}")

def layout():
    return html.Div([
        create_dashboard("{app_name}", "{app_id}")
    ])
""")

with open("pages/home.py", "w") as f:
    f.write("""import dash
from dash import html

dash.register_page(__name__, path='/', name="Home")

def layout():
    return html.Div([
        html.H1("Welcome to Software License Optimization"),
        html.P("Please select a software from the sidebar to view its detailed analysis and predictions.")
    ], style={"padding": "40px"})
""")

print("Pages generated.")
