import os
import sys
import pandas as pd
import glob

# Add src to the Python path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src'))

from database import init_db, get_session, UserLicense, LicenseUsage

def load_data():
    init_db()
    session = get_session()
    
    # Check if already populated
    if session.query(UserLicense).count() > 0:
        print("User data already loaded.")
        session.close()
        return

    # Map CSV prefixes to app_ids
    app_mapping = {
        'adobe_creative_cloud': 'adobe',
        'crowdstrike_endpoint_security': 'crowdstrike',
        'microsoft_m365_e3': 'microsoft',
        'salesforce_crm_sales_cloud': 'salesforce',
        'sap_payroll_processing': 'sap'
    }
    
    userdata_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'userdata')
    csv_files = glob.glob(os.path.join(userdata_dir, '*.csv'))
    
    for file in csv_files:
        basename = os.path.basename(file)
        app_id = None
        for key, val in app_mapping.items():
            if basename.startswith(key):
                app_id = val
                break
                
        if not app_id:
            app_id = basename.split('_')[0]
            
        print(f"Loading {basename} mapped to app_id: {app_id}")
        
        df = pd.read_csv(file)
        for _, row in df.iterrows():
            record = UserLicense(
                user_id=row.get('user_id'),
                employee_id=row.get('employee_id'),
                full_name=row.get('full_name'),
                email=row.get('email'),
                department=row.get('department'),
                plant_location=row.get('plant_location'),
                designation=row.get('designation'),
                product_name=row.get('product_name'),
                license_type=row.get('license_type'),
                device_type=row.get('device_type'),
                license_activation_date=row.get('license_activation_date'),
                last_login_date=row.get('last_login_date'),
                login_count_last_30_days=row.get('login_count_last_30_days'),
                avg_session_duration_min=row.get('avg_session_duration_min'),
                license_status=row.get('license_status'),
                app_id=app_id
            )
            session.add(record)
            
        session.commit()
        
    print("User data loaded successfully.")
    session.close()

if __name__ == '__main__':
    load_data()
