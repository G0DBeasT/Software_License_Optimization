import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_mock_data(software_name, folder_name, seed_idx, num_instances=50):
    np.random.seed(42 + seed_idx) # Unique seed per software
    
    # Generate dates (monthly intervals ending in previous month)
    end_date = datetime.now().replace(day=1) - timedelta(days=1)
    dates = []
    curr_date = end_date
    for _ in range(num_instances):
        dates.append(curr_date)
        curr_date = curr_date.replace(day=1) - timedelta(days=1)
    dates.reverse()
    
    # Mock data ranges
    base_purchased = np.random.randint(100, 500)
    purchased = np.array([base_purchased] * 25 + [int(base_purchased * 1.2)] * (num_instances - 25))
    
    base_usage = np.linspace(base_purchased * 0.5, base_purchased * 0.85, num_instances)
    noise = np.random.normal(0, base_purchased * 0.05, num_instances)
    used = np.clip(base_usage + noise, 10, purchased).astype(int)
    
    predicted_optimal = np.clip(used + np.random.randint(-5, 10, num_instances), 10, purchased).astype(int)
    
    wasted = purchased - used
    
    # Real-world license prices mapped to software
    prices = {
        "SAP": 1600,
        "Power BI": 14,
        "APEX": 122,
        "IBM": 42,
        "PAM": 150
    }
    cost_per_license = prices.get(software_name, 500)
    wasted_cost = wasted * cost_per_license
    
    df = pd.DataFrame({
        'Date': dates,
        'Software': [software_name] * num_instances,
        'Licenses_Purchased': purchased,
        'Licenses_Used': used,
        'Predicted_Optimal_Licenses': predicted_optimal,
        'Unused_Licenses': wasted,
        'Wasted_Cost_USD': wasted_cost
    })
    
    df['Date'] = df['Date'].dt.strftime('%Y-%m')
    
    data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
    os.makedirs(data_dir, exist_ok=True)
    file_path = os.path.join(data_dir, f'mock_{software_name.lower().replace(" ", "")}_data.csv')
    df.to_csv(file_path, index=False)
    print(f"Generated {num_instances} rows for {software_name} at {file_path}")

if __name__ == "__main__":
    apps = [
        ("SAP", "sap"),
        ("Power BI", "powerbi"),
        ("APEX", "apex"),
        ("IBM", "ibm"),
        ("PAM", "pam")
    ]
    for idx, (name, folder) in enumerate(apps):
        generate_mock_data(name, folder, idx, 50)
