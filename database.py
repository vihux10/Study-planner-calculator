from engine import app
import logging

# Configure production logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
)

# Application object for WSGI servers
application = app

if __name__ == "__main__":
    # Start the production-ready Flask instance
    app.run()
