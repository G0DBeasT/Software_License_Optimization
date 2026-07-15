import sys
import os
from dotenv import load_dotenv

load_dotenv()

# Add src to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.app import app
from src.database import init_db

if __name__ == '__main__':
    # Initialize database tables if they don't exist
    init_db()
    
    # Run the Dash server using env variables
    debug_mode = os.getenv("DASH_DEBUG", "True").lower() == "true"
    port = int(os.getenv("DASH_PORT", 8050))
    app.run(debug=debug_mode, port=port)
