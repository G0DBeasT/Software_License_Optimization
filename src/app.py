import dash
from dash import Dash, html, dcc
import dash_bootstrap_components as dbc
import dash_auth
import os
from components import page_header

app = Dash(__name__, use_pages=True, external_stylesheets=[dbc.themes.BOOTSTRAP], suppress_callback_exceptions=True)
app.server.secret_key = os.getenv('SECRET_KEY', 'a-very-secret-key-change-in-production')

# Add Basic Authentication
VALID_USERNAME_PASSWORD_PAIRS = {
    os.getenv('ADMIN_USER', 'admin'): os.getenv('ADMIN_PASS', 'admin123')
}
auth = dash_auth.BasicAuth(app, VALID_USERNAME_PASSWORD_PAIRS)
app.title = "License Optimization"

sidebar = html.Div(
    [
        html.H2("Software Tools", className="display-6", style={"fontSize": "1.5rem", "fontWeight": "600", "marginBottom": "20px"}),
        html.Hr(),
        dbc.Nav(
            [
                dbc.NavLink(
                    f"{page['name']}", href=page["relative_path"], active="exact", className="nav-link-custom"
                )
                for page in dash.page_registry.values()
            ],
            vertical=True,
            pills=True,
        ),
    ],
    className="sidebar"
)

content = html.Div(
    [
        page_header("Software License Optimization"),
        html.Div(dash.page_container, style={"padding": "20px"})
    ],
    className="main-content"
)

app.layout = html.Div([sidebar, content], className="app-container")

