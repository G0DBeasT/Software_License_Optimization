import dash
from dash import html, dcc, callback, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import pandas as pd
from components import page_header, kpi_card
from database import get_session, InventoryItem

dash.register_page(__name__, path='/inventory', name="Inventory Overview", order=2)

def get_categories():
    session = get_session()
    categories = session.query(InventoryItem.category).distinct().all()
    session.close()
    return [c[0] for c in categories if c[0]]

def layout():
    categories = get_categories()
    options = [{"label": c.replace('_', ' '), "value": c} for c in categories]
    first_category = categories[0] if categories else None

    if not categories:
        return html.Div([
            page_header("Inventory Overview"),
            html.Div("No inventory data found. Please add data using the 'Add Company Data' page.", style={"padding": "32px"})
        ])

    return html.Div([
        page_header("Inventory Overview"),
        
        html.Div([
            html.Div("Select Software Category:", className="card-title-sm"),
            dcc.Dropdown(
                id='inventory-category-selector',
                options=options,
                value=first_category,
                clearable=False,
                style={"maxWidth": "400px"}
            )
        ], style={"padding": "32px 32px 0 32px", "maxWidth": "1400px", "margin": "0 auto"}),
        
        html.Div(id='inventory-dashboard-container', style={"padding": "32px", "maxWidth": "1400px", "margin": "0 auto"})
    ])

@callback(
    Output('inventory-dashboard-container', 'children'),
    Input('inventory-category-selector', 'value')
)
def update_inventory_dashboard(category):
    if not category:
        return html.Div("No data available.")
        
    session = get_session()
    items = session.query(InventoryItem).filter_by(category=category).all()
    session.close()
    
    if not items:
         return html.Div("No products found for this category.")
         
    df = pd.DataFrame([{
        "Product": item.product_name,
        "Licenses": item.license_count
    } for item in items])
    
    df = df[df["Licenses"] > 0]
    
    # aggregate dupes
    df = df.groupby("Product", as_index=False)["Licenses"].sum()
    
    total_products = len(df)
    total_licenses = int(df["Licenses"].sum())
    
    # sort descending
    df = df.sort_values(by="Licenses", ascending=True) 
    
    # get top 30
    if len(df) > 30:
        df = df.tail(30)
        
    layout_opts = dict(
        template="plotly_white",
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    color_map = {
        'Factory_Network': '#4C9AFF',
        'SAP': '#36B37E',
        'Genpo_Software': '#FFAB00',
        'Salesforce': '#6554C0',
        'Global_Software': '#FF5630',
        'Utilities_and_Program': '#00B8D9',
        'OracleSiebel__Informatica': '#D63384'
    }
    color_palette = [
        '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#D4A5A5',
        '#9B59B6', '#16A085', '#27AE60', '#2980B9', '#8E44AD',
        '#F39C12', '#D35400', '#C0392B', '#1ABC9C', '#2ECC71',
        '#3498DB', '#E74C3C', '#E67E22', '#16A085', '#8E44AD'
    ]
    if category in color_map:
        bar_color = color_map[category]
    else:
        color_idx = sum(ord(c) for c in category) % len(color_palette)
        bar_color = color_palette[color_idx]

    fig = px.bar(
        df, 
        y="Product", 
        x="Licenses", 
        orientation='h', 
        title=f"License Counts for {category.replace('_', ' ')} (Top Products)",
        text="Licenses"
    )
    
    fig.update_traces(marker_color=bar_color, textposition='outside', hoverinfo='none', hovertemplate=None)
    fig.update_layout(**layout_opts, yaxis_title="Product", xaxis_title="License Count", height=max(400, len(df)*35), uniformtext_minsize=8, uniformtext_mode='hide', hovermode=False)
    
    return html.Div([
        html.Div([
            kpi_card("Total Unique Products", f"{total_products}"),
            kpi_card("Total Licenses", f"{total_licenses:,}")
        ], style={"display": "flex", "flexWrap": "wrap", "margin": "0 -12px"}),
        html.Div([
            html.Div("Product License Distribution", className="card-title-sm"),
            html.Div([
                dcc.Graph(figure=fig, config={'displayModeBar': False})
            ], className="graph-container")
        ], className="apple-card", style={"width": "100%"})
    ])
