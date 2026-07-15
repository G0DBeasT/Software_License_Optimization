import base64
import io
import pandas as pd
from database import get_session, InventoryItem

def process_unified_excel_upload(contents, category_name):
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)
    
    try:
        xl = pd.ExcelFile(io.BytesIO(decoded))
        session = get_session()
        added_count = 0
        
        for sheet_name in xl.sheet_names:
            # Load sheet, attempting to find headers dynamically
            df = xl.parse(sheet_name)
            
            # If the first row contains 'product' or 'count', we assume it's the header.
            # Otherwise we'll scan the first few rows to find the true header
            header_idx = -1
            for i, row in df.iterrows():
                row_str = ' '.join([str(x).lower() for x in row.values if pd.notna(x)])
                if 'product' in row_str or 'license' in row_str or 'name' in row_str or 's.no' in row_str:
                    header_idx = i
                    break
                    
            if header_idx != -1:
                df.columns = df.iloc[header_idx]
                df = df.iloc[header_idx+1:].reset_index(drop=True)
            
            prod_col = None
            count_col = None
            
            # Find the product column and count column
            for col in df.columns:
                c = str(col).lower()
                if not prod_col and ('product' in c or 'name' in c or 'software' in c or 'utility' in c):
                    prod_col = col
                elif not count_col and ('count' in c or 'qty' in c or 'quantity' in c or 'total' in c or 'license' in c):
                    count_col = col
            
            if not prod_col or not count_col:
                continue 
                
            for _, row in df.iterrows():
                p_name = str(row[prod_col])
                c_val = row[count_col]
                
                if pd.isna(p_name) or p_name.strip() == '' or p_name == 'nan':
                    continue
                    
                try:
                    c_val = int(float(c_val))
                except:
                    c_val = 0
                    
                if c_val > 0:
                    item = InventoryItem(
                        category=category_name,
                        product_name=p_name.strip(),
                        license_count=c_val
                    )
                    session.add(item)
                    added_count += 1
                    
        session.commit()
        session.close()
        
        if added_count > 0:
            return f"Success: Uploaded {added_count} products for category '{category_name}'."
        else:
            return "Error: Could not find valid product/count columns in the uploaded file."
            
    except Exception as e:
        return f"Error reading Excel file: {str(e)}"
