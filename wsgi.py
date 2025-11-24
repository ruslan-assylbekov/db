import os
from dotenv import load_dotenv
from app_new import app

# Load environment variables
load_dotenv()

# Configure for production
app.config['DEBUG'] = False

if __name__ == "__main__":
    app.run()
