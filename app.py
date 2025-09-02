import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import atexit

# Configure logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Configure the database
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///trading_platform.db")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize the app with the extension
db.init_app(app)

# Initialize scheduler
scheduler = BackgroundScheduler()

with app.app_context():
    # Import models to ensure they're registered
    import models  # noqa: F401
    
    # Create all database tables
    db.create_all()
    
    # Initialize default settings if they don't exist
    from models import Settings
    if not Settings.query.first():
        default_settings = Settings(
            tradestation_api_key="",
            tradestation_secret_key="",
            profit_goal=0.0,
            current_profit=0.0
        )
        db.session.add(default_settings)
        db.session.commit()

# Import routes after app initialization
import routes  # noqa: F401

# Start the trading engine scheduler
from trading_engine import trade_cycle
scheduler.add_job(
    func=trade_cycle,
    trigger=IntervalTrigger(minutes=5),
    id='trading_cycle',
    name='Execute trading strategies every 5 minutes',
    replace_existing=True
)

if not scheduler.running:
    scheduler.start()

# Shut down the scheduler when exiting the app
atexit.register(lambda: scheduler.shutdown())
