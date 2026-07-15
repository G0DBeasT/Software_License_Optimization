from dash import html

def page_header(title):
    return html.Div([
        html.H1(title, className="apple-header-title")
    ], className="glass-topbar")

def kpi_card(title, value, color_class=""):
    return html.Div([
        html.Div(title, className="card-title-sm"),
        html.Div(value, className=f"card-value-lg {color_class}"),
    ], className="apple-card", style={"flex": "1", "minWidth": "250px", "margin": "0 12px 24px 12px"})
