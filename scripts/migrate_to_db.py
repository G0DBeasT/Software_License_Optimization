import os
import pandas as pd
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.database import init_db, get_session, Software, LicenseUsage
from src.config_manager import get_apps

def migrate():
    # Initialize the database schemas
    init_db()
    session = get_session()
    
    # 1. Migrate Software Configuration
    apps = get_apps()
    for app_id, data in apps.items():
        # Check if already exists
        existing_software = session.query(Software).filter_by(app_id=app_id).first()
        if not existing_software:
            software = Software(
                app_id=app_id,
                name=data['name'],
                price=data['price']
            )
            session.add(software)
    
    session.commit()
    
    # 2. Migrate License Usage CSV Data
    for app_id in apps.keys():
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        csv_path = os.path.join(BASE_DIR, "data", "mock_license_data.csv")
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path)
            
            # Check if data already exists for this app to prevent duplicates
            existing_count = session.query(LicenseUsage).filter_by(app_id=app_id).count()
            if existing_count == 0:
                print(f"Migrating data for {app_id}...")
                for _, row in df.iterrows():
                    # Handle NaNs from the pandas dataframe
                    used = row['Licenses_Used']
                    predicted = row['Predicted_Optimal_Licenses']
                    unused = row['Unused_Licenses']
                    wasted = row['Wasted_Cost_USD']
                    month_index = row.get('Month_Index', None)
                    
                    usage = LicenseUsage(
                        app_id=app_id,
                        date=row['Date'],
                        licenses_purchased=int(row['Licenses_Purchased']),
                        licenses_used=int(used) if pd.notna(used) else None,
                        predicted_optimal_licenses=int(predicted) if pd.notna(predicted) else None,
                        unused_licenses=int(unused) if pd.notna(unused) else None,
                        wasted_cost_usd=float(wasted) if pd.notna(wasted) else None,
                        month_index=int(month_index) if pd.notna(month_index) else None
                    )
                    session.add(usage)
    
    session.commit()
    session.close()
    print("Migration complete!")

if __name__ == "__main__":
    migrate()
