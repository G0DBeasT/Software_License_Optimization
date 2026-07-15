import dash
from dash import html, dcc, callback, Input, Output
from components import page_header
from dashboard_factory import create_dashboard
from config_manager import get_apps

dash.register_page(__name__, path='/', name="Analysis", order=1)

def layout():
    apps = get_apps()
    options = [{"label": data["name"], "value": app_id} for app_id, data in apps.items()]
    first_app = list(apps.keys())[0] if apps else None
    
    return html.Div([
        page_header("Software Analysis"),
        
        # Dropdown container
        html.Div([
            html.Div("Select Software to Analyze:", className="card-title-sm"),
            dcc.Dropdown(
                id='analysis-app-selector',
                options=options,
                value=first_app,
                clearable=False,
                style={"maxWidth": "300px"}
            )
        ], style={"padding": "32px 32px 0 32px", "maxWidth": "1400px", "margin": "0 auto"}),
        
        # Dashboard container (this will inject the UI from dashboard_factory)
        html.Div(id='analysis-dashboard-container')
    ])

@callback(
    Output('analysis-dashboard-container', 'children'),
    Input('analysis-app-selector', 'value')
)
def update_dashboard(app_id):
    if not app_id:
        return html.Div("No apps registered.")
    apps = get_apps()
    app_name = apps.get(app_id, {}).get("name", app_id)
    return create_dashboard(app_name, app_id)
