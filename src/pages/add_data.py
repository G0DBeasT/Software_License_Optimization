import dash
from dash import html, dcc, callback, Input, Output, State, no_update
from components import page_header
from database import get_session, InventoryItem
from data_processor import process_unified_excel_upload

dash.register_page(__name__, name="Add Company Data", order=3, path="/add-data")

def layout():
    return html.Div([
        page_header("Add Inventory Data"),
        html.Div([
            html.Div("Manual Entry or Excel Upload", className="card-title-sm"),
            html.Div("Type a Category Name, then either add a single product manually or upload an Excel file to bulk import under this category.", style={"color": "#86868b", "marginBottom": "20px"}),
            
            html.Div([
                html.Label("Category / Company Name (Required)"),
                dcc.Input(id='input-category', type='text', placeholder='e.g., Factory_Network', style={"width": "100%", "marginBottom": "25px", "padding": "8px", "borderRadius": "4px", "border": "1px solid #ccc"}),
                
                html.Hr(),
                html.H5("For Complete Sheet Upload", style={"marginBottom": "15px"}),
                
                dcc.Upload(
                    id='upload-data',
                    children=html.Div([
                        'Drag and Drop or ',
                        html.A('Select an Excel File', style={"color": "#007AFF", "fontWeight": "bold"})
                    ]),
                    style={
                        'width': '100%',
                        'height': '60px',
                        'lineHeight': '60px',
                        'borderWidth': '2px',
                        'borderStyle': 'dashed',
                        'borderRadius': '8px',
                        'borderColor': '#007AFF',
                        'textAlign': 'center',
                        'marginBottom': '25px',
                        'cursor': 'pointer',
                        'backgroundColor': '#F5F5F7'
                    },
                    multiple=False,
                    accept='.xlsx, .xls'
                ),
                
                html.Hr(),
                html.H5("For Single Product Addup", style={"marginBottom": "15px"}),
                
                html.Label("Product Name"),
                dcc.Input(id='input-product', type='text', placeholder='e.g., AutoCAD', style={"width": "100%", "marginBottom": "15px", "padding": "8px", "borderRadius": "4px", "border": "1px solid #ccc"}),
                
                html.Label("License Count"),
                dcc.Input(id='input-count', type='number', placeholder='0', style={"width": "100%", "marginBottom": "20px", "padding": "8px", "borderRadius": "4px", "border": "1px solid #ccc"}),
                
                html.Button('Add Single Entry', id='btn-add-entry', n_clicks=0, style={"backgroundColor": "#007AFF", "color": "white", "border": "none", "padding": "10px 20px", "borderRadius": "8px", "cursor": "pointer", "fontWeight": "bold"}),
            ]),
            
            html.Div(id='add-status', style={"marginTop": "20px", "fontWeight": "500"})
            
        ], className="apple-card", style={"maxWidth": "600px", "margin": "32px auto"})
    ])

@callback(
    Output('add-status', 'children'),
    Output('add-status', 'style'),
    Output('input-product', 'value'),
    Output('input-count', 'value'),
    Input('btn-add-entry', 'n_clicks'),
    Input('upload-data', 'contents'),
    State('upload-data', 'filename'),
    State('input-category', 'value'),
    State('input-product', 'value'),
    State('input-count', 'value'),
    prevent_initial_call=True
)
def handle_add_entry(n_clicks, upload_contents, upload_filename, category, product, count):
    ctx = dash.callback_context
    triggered_id = ctx.triggered[0]['prop_id'].split('.')[0] if ctx.triggered else None

    if not category:
        return "Please enter a Category / Company Name first.", {"color": "red", "marginTop": "20px"}, no_update, no_update
        
    if triggered_id == 'upload-data':
        if not upload_contents:
            return no_update
        
        result = process_unified_excel_upload(upload_contents, category.strip())
        color = "green" if "Success" in result else "red"
        return result, {"color": color, "marginTop": "20px"}, "", ""
        
    elif triggered_id == 'btn-add-entry':
        if not product or count is None:
            return "Please fill in Product Name and License Count.", {"color": "red", "marginTop": "20px"}, no_update, no_update
            
        try:
            session = get_session()
            new_item = InventoryItem(
                category=category.strip(),
                product_name=product.strip(),
                license_count=int(count)
            )
            session.add(new_item)
            session.commit()
            session.close()
            return f"Successfully added {product} to {category}!", {"color": "green", "marginTop": "20px"}, "", ""
        except Exception as e:
            return f"Database error: {str(e)}", {"color": "red", "marginTop": "20px"}, no_update, no_update

    return no_update
