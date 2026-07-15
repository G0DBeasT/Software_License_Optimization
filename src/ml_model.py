import pandas as pd
import numpy as np
from prophet import Prophet
import os

from database import get_session, Software, LicenseUsage

def run_predictions_for_all_apps():
    """
    Run Prophet model for all apps in db to get next month predictions.
    """
    session = get_session()
    apps = session.query(Software).all()
    
    for app in apps:
        app_id = app.app_id
        
        # get historical data without future rows
        query = session.query(LicenseUsage).filter(
            LicenseUsage.app_id == app_id,
            LicenseUsage.licenses_used.isnot(None)
        ).order_by(LicenseUsage.id.asc())
        
        df = pd.read_sql(query.statement, session.bind)
        
        if df.empty:
            continue
            
        df = df.copy()
        
        # Format for Prophet: needs 'ds' (datetime) and 'y' (target)
        df_prophet = df[['date', 'licenses_used']].copy()
        df_prophet.rename(columns={'date': 'ds', 'licenses_used': 'y'}, inplace=True)
        # Convert ds to proper datetime format
        df_prophet['ds'] = pd.to_datetime(df_prophet['ds'], format='%Y-%m')
        
        # train Prophet model
        m = Prophet(yearly_seasonality=False, weekly_seasonality=False, daily_seasonality=False)
        m.fit(df_prophet)
        
        # predict historical + 1 next month
        future = m.make_future_dataframe(periods=1, freq='M')
        forecast = m.predict(future)
        
        # get historical preds for trendline
        historical_predictions = forecast['yhat'].iloc[:-1].values
        
        # add 5% buffer to predictions
        df['Predicted_Optimal_Licenses'] = np.ceil(historical_predictions * 1.05).astype(int)
        
        # predict next month (the last row in the forecast)
        next_month_pred = forecast['yhat'].iloc[-1]
        next_optimal_prediction = int(np.ceil(next_month_pred * 1.05))
        
        # get next month string
        next_date = forecast['ds'].iloc[-1].strftime('%Y-%m')
        
        latest_purchased = int(df['licenses_purchased'].iloc[-1])
        
        # remove old future preds to prevent duplicates
        session.query(LicenseUsage).filter(
            LicenseUsage.app_id == app_id,
            LicenseUsage.licenses_used.is_(None)
        ).delete()
        
        # insert new future row
        future_usage = LicenseUsage(
            app_id=app_id,
            date=next_date,
            licenses_purchased=latest_purchased,
            licenses_used=None, # Unknown since it's in the future
            predicted_optimal_licenses=next_optimal_prediction,
            unused_licenses=None,
            wasted_cost_usd=None
        )
        
        for i, row in df.iterrows():
            record = session.query(LicenseUsage).filter_by(id=int(row['id'])).first()
            if record:
                record.predicted_optimal_licenses = int(row['Predicted_Optimal_Licenses'])
        
        session.add(future_usage)
        session.commit()
        print(f"[{app_id}] ML done. Next month optimal: {next_optimal_prediction}")
        
    session.close()

if __name__ == "__main__":
    print("Running predictions...")
    run_predictions_for_all_apps()
    print("Done.")
