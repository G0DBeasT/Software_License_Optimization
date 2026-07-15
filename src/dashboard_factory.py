import dash
from dash import dcc, html, Input, Output, callback
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

from components import page_header, kpi_card

from database import engine

def create_dashboard(app_name, folder_name):
    query = f"SELECT * FROM license_usage WHERE app_id = '{folder_name}' ORDER BY id ASC"
    df = pd.read_sql(query, engine)
    
    # fix column cases
    df.rename(columns={
        'date': 'Date',
        'licenses_purchased': 'Licenses_Purchased',
        'licenses_used': 'Licenses_Used',
        'predicted_optimal_licenses': 'Predicted_Optimal_Licenses',
        'unused_licenses': 'Unused_Licenses',
        'wasted_cost_usd': 'Wasted_Cost_USD',
        'month_index': 'Month_Index'
    }, inplace=True)
    
    price_query = f"SELECT price FROM software WHERE app_id = '{folder_name}'"
    price_df = pd.read_sql(price_query, engine)
    app_price = price_df['price'].iloc[0] if not price_df.empty else 500
    
    # load preds
    if df.empty:
        return html.Div(f"No data available for {app_name}.")
        
    # see if last row is prediction
    is_future_pred = pd.isna(df['Licenses_Used'].iloc[-1])
    
    if is_future_pred:
        next_optimal_prediction = int(df['Predicted_Optimal_Licenses'].iloc[-1])
        historical_df = df.iloc[:-1] # drop future row
    else:
        # fallback if no pred row
        next_optimal_prediction = int(df['Predicted_Optimal_Licenses'].iloc[-1]) if 'Predicted_Optimal_Licenses' in df.columns else "N/A"
        historical_df = df

    # last 12 months for chart
    df_visual = df.tail(12)

    layout_opts = dict(
        template="plotly_white",
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    # Line Graph
    fig_line = go.Figure()
    fig_line.add_trace(go.Scatter(x=df_visual['Date'], y=df_visual['Licenses_Purchased'], mode='lines', name='Purchased', line=dict(color='#001F3F', dash='dash'))) 
    fig_line.add_trace(go.Scatter(x=df_visual['Date'], y=df_visual['Licenses_Used'], mode='lines+markers', name='Actual Used', line=dict(color='#004080'))) 
    fig_line.add_trace(go.Scatter(x=df_visual['Date'], y=df_visual['Predicted_Optimal_Licenses'], mode='lines', name='Predicted Optimal', line=dict(color='#007AFF'))) 
    fig_line.update_layout(**layout_opts, yaxis_title="Licenses", hovermode="x unified")
    fig_line.update_xaxes(dtick="M1", tickformat="%b %Y")

    # Pie Chart
    latest_data = historical_df.iloc[-1] if not historical_df.empty else pd.Series({'Licenses_Used': 0, 'Unused_Licenses': 0})
    fig_pie = go.Figure(data=[go.Pie(
        labels=['Used', 'Unused (Wasted)'], 
        values=[latest_data['Licenses_Used'], latest_data['Unused_Licenses']], 
        hole=0.75, 
        marker_colors=['#004080', '#66B2FF'],
        textinfo='percent',
        textposition='outside',
        hoverinfo='label+percent+value',
        rotation=90
    )])
    
    pie_layout_opts = layout_opts.copy()
    pie_layout_opts.update(
        margin=dict(l=100, r=100, t=60, b=60),
        showlegend=True, 
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5)
    )
    fig_pie.update_layout(**pie_layout_opts)

    # Bar Graph
    fig_bar = px.bar(df_visual, x='Date', y='Wasted_Cost_USD', text_auto='.2s')
    fig_bar.update_traces(marker_color='#66B2FF')
    fig_bar.update_layout(**layout_opts, yaxis_title="Wasted Cost ($)")
    fig_bar.update_xaxes(dtick="M1", tickformat="%b %Y")

    return html.Div([
        # Main Container
        html.Div([
            # KPI row
            html.Div([
                kpi_card("Total Licenses Purchased", f"{int(historical_df['Licenses_Purchased'].iloc[-1]) if not historical_df.empty else 0}", "style-color-navy"),
                kpi_card("Licenses Used (Latest)", f"{int(historical_df['Licenses_Used'].iloc[-1]) if not historical_df.empty else 0}", "style-color-darkblue"),
                kpi_card("Predicted Optimal Next", f"{next_optimal_prediction}", "style-color-blue"),
            ], style={"display": "flex", "flexWrap": "wrap", "margin": "0 -12px"}),

            # Charts row 1
            html.Div([
                # Line Graph Card
                html.Div([
                    html.Div("Usage vs Predictions Over Time", className="card-title-sm"),
                    html.Div([
                        dcc.Graph(figure=fig_line, config={'displayModeBar': False})
                    ], className="graph-container")
                ], className="apple-card", style={"flex": "2", "minWidth": "500px", "marginRight": "24px"}),
                
                # Pie Chart Card
                html.Div([
                    html.Div("Current Month Allocation", className="card-title-sm"),
                    html.Div([
                        dcc.Graph(figure=fig_pie, config={'displayModeBar': False})
                    ], className="graph-container")
                ], className="apple-card", style={"flex": "1", "minWidth": "300px"})
            ], style={"display": "flex", "flexWrap": "wrap"}),

            # Charts row 2
            html.Div([
                html.Div([
                    html.Div("Wasted Cost Over Time", className="card-title-sm"),
                    html.Div(f"Price for single license: ${app_price}", style={"fontSize": "13px", "color": "#86868b", "marginBottom": "12px", "fontWeight": "500"}),
                    html.Div([
                        dcc.Graph(figure=fig_bar, config={'displayModeBar': False})
                    ], className="graph-container")
                ], className="apple-card", style={"width": "100%"})
            ])

        ], style={"padding": "32px", "maxWidth": "1400px", "margin": "0 auto"})
    ])
