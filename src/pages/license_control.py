import dash
from dash import html, dcc, callback, Input, Output, State, no_update
import dash_ag_grid as dag
import pandas as pd
from datetime import datetime

from components import page_header
from database import get_session, UserLicense

dash.register_page(__name__, name="License Control", order=2)

def layout():
    session = get_session()
    apps = session.query(UserLicense.app_id).distinct().all()
    apps = [a[0] for a in apps if a[0]]
    # Format labels
    options = [{"label": a.replace("_", " ").title(), "value": a} for a in apps]
    first_app = apps[0] if apps else None
    session.close()
    
    return html.Div([
        page_header("License Control"),
        html.Div([
            html.Div("Select Software to Manage:", className="card-title-sm"),
            dcc.Dropdown(
                id='app-selector-advanced',
                options=options,
                value=first_app,
                clearable=False,
                style={"marginBottom": "24px", "maxWidth": "300px"}
            ),
            
            html.Div([
                dcc.Dropdown(
                    id='filter-type-dropdown',
                    options=[
                        {'label': 'Days Not Login', 'value': 'days'},
                        {'label': 'User Name or Emp ID', 'value': 'search'},
                        {'label': 'License Status', 'value': 'status'},
                    ],
                    value=None,
                    placeholder='Sort By',
                    clearable=True,
                    style={"flex": "1", "marginRight": "16px", "minWidth": "250px"}
                ),
                
                html.Div([
                    dcc.Input(id='filter-input-days', type='number', placeholder='Enter number of days (e.g. 5)', style={"width": "100%", "padding": "6px", "border": "1px solid #ccc", "borderRadius": "4px"}),
                ], id='container-days', style={"flex": "2"}),
                
                html.Div([
                    dcc.Input(id='filter-input-search', type='text', placeholder='Enter User Name or Emp ID...', style={"width": "100%", "padding": "6px", "border": "1px solid #ccc", "borderRadius": "4px"}),
                ], id='container-search', style={"flex": "2", "display": "none"}),
                
                html.Div([
                    dcc.Dropdown(id='filter-input-status', options=[
                        {'label': 'Active', 'value': 'Active'},
                        {'label': 'Deactivated', 'value': 'Suspended'}
                    ], placeholder='Select Status...', style={"width": "100%"}),
                ], id='container-status', style={"flex": "2", "display": "none"}),
                
            ], style={"display": "flex", "marginBottom": "24px", "maxWidth": "700px"}),
            
            dag.AgGrid(
                id='license-ag-grid',
                className="ag-theme-alpine",
                columnDefs=[
                    {"field": "product_name", "headerName": "Product", "sortable": True, "suppressMenu": True},
                    {"field": "full_name", "headerName": "User Name", "sortable": True, "suppressMenu": True},
                    {"field": "employee_id", "headerName": "Emp ID", "sortable": True, "suppressMenu": True},
                    {"field": "user_id", "headerName": "User ID", "sortable": True, "suppressMenu": True},
                    {"field": "license_activation_date", "headerName": "Activation Time", "sortable": True, "suppressMenu": True},
                    {"field": "license_deactivation_date", "headerName": "Deactivation Time", "sortable": True, "suppressMenu": True},
                    {"field": "days_not_login", "headerName": "Days Not Login", "sortable": True, "suppressMenu": True},
                    {
                        "field": "license_status", 
                        "headerName": "Status", 
                        "cellRenderer": "StatusToggle",
                        "sortable": True,
                        "suppressMenu": True
                    }
                ],
                rowData=[],
                dashGridOptions={"rowSelection": "single", "getRowId": "params.data.id"},
                style={"height": "600px", "width": "100%"}
            )
            
        ], className="apple-card")
    ], style={"padding": "32px", "maxWidth": "1400px", "margin": "0 auto"})

def get_grid_data(app_id):
    session = get_session()
    records = session.query(UserLicense).filter(UserLicense.app_id == app_id).all()
    session.close()
    
    data = []
    today = datetime.now()
    
    for r in records:
        # calc days not login
        days_not_login = "-"
        if r.last_login_date:
            try:
                # handle string dates
                last_login_str = str(r.last_login_date).split(" ")[0]
                last_login = datetime.strptime(last_login_str, "%Y-%m-%d")
                days_not_login = (today - last_login).days
                if days_not_login < 0: 
                    days_not_login = 0
            except Exception:
                pass
                
        deactivation_time = r.license_deactivation_date
        if r.license_status == "Active" or not deactivation_time:
            deactivation_time = "-"
            
        data.append({
            "id": r.id,
            "product_name": r.product_name,
            "full_name": r.full_name,
            "employee_id": r.employee_id,
            "user_id": r.user_id,
            "license_activation_date": r.license_activation_date,
            "license_deactivation_date": deactivation_time,
            "days_not_login": days_not_login,
            "license_status": r.license_status,
            "last_login_date": r.last_login_date
        })
    return data

@callback(
    Output('container-days', 'style'),
    Output('container-search', 'style'),
    Output('container-status', 'style'),
    Input('filter-type-dropdown', 'value')
)
def toggle_filter_inputs(filter_type):
    base_style = {"flex": "2"}
    hidden_style = {"display": "none"}
    
    if filter_type == 'days': return base_style, hidden_style, hidden_style
    elif filter_type == 'search': return hidden_style, base_style, hidden_style
    elif filter_type == 'status': return hidden_style, hidden_style, base_style
    
    return hidden_style, hidden_style, hidden_style

@callback(
    Output('license-ag-grid', 'rowData'),
    Input('app-selector-advanced', 'value'),
    Input('license-ag-grid', 'cellValueChanged'),
    Input('filter-type-dropdown', 'value'),
    Input('filter-input-days', 'value'),
    Input('filter-input-search', 'value'),
    Input('filter-input-status', 'value'),
    prevent_initial_call=False
)
def update_grid(app_id, changed_cells, filter_type, filter_days, filter_search, filter_status):
    ctx = dash.callback_context
    triggered_id = ctx.triggered[0]['prop_id'].split('.')[0] if ctx.triggered else None

    # toggle status
    if triggered_id == 'license-ag-grid' and changed_cells:
        for cell in changed_cells:
            if cell['colId'] == 'license_status':
                record_id = cell['data']['id']
                new_status = cell['value']
                
                session = get_session()
                record = session.query(UserLicense).filter(UserLicense.id == record_id).first()
                if record:
                    record.license_status = new_status
                    if new_status != "Active":
                        # set today as deactivation date
                        record.license_deactivation_date = datetime.now().strftime("%Y-%m-%d")
                    else:
                        # clear date if activated
                        record.license_deactivation_date = None
                        
                    session.commit()
                session.close()
    
    if not app_id:
        return []
        
    data = get_grid_data(app_id)
    
    # apply filters
    if filter_type == 'days' and filter_days is not None:
        filtered = []
        for r in data:
            if r['days_not_login'] != "-" and r['days_not_login'] >= filter_days:
                filtered.append(r)
        data = filtered
    elif filter_type == 'search' and filter_search:
        s = filter_search.lower()
        data = [r for r in data if s in str(r.get('full_name','')).lower() or s in str(r.get('employee_id','')).lower() or s in str(r.get('user_id','')).lower()]
    elif filter_type == 'status' and filter_status:
        data = [r for r in data if r.get('license_status') == filter_status]
        
    return data
