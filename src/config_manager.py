from database import get_session, Software

def get_apps():
    session = get_session()
    apps = session.query(Software).all()
    session.close()
    
    if not apps:
        # Provide some fallback or seed data if db is totally empty
        return {}
        
    return {app.app_id: {"name": app.name, "price": app.price} for app in apps}

def save_apps(apps_dict):
    # Saving is now managed via standard database inserts rather than a JSON file
    pass
