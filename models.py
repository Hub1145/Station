from app import db
from datetime import datetime
from cryptography.fernet import Fernet
import os
import json

class Settings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tradestation_api_key = db.Column(db.Text)
    tradestation_secret_key = db.Column(db.Text)
    profit_goal = db.Column(db.Float, default=0.0)
    current_profit = db.Column(db.Float, default=0.0)
    encryption_key = db.Column(db.String(128))
    
    def __init__(self, **kwargs):
        super(Settings, self).__init__(**kwargs)
        if not self.encryption_key:
            self.encryption_key = Fernet.generate_key().decode()
    
    def get_cipher(self):
        return Fernet(self.encryption_key.encode())
    
    def set_tradestation_api_key(self, key):
        if key:
            cipher = self.get_cipher()
            self.tradestation_api_key = cipher.encrypt(key.encode()).decode()
        else:
            self.tradestation_api_key = ""
    
    def get_tradestation_api_key(self):
        if self.tradestation_api_key:
            cipher = self.get_cipher()
            return cipher.decrypt(self.tradestation_api_key.encode()).decode()
        return ""
    
    def set_tradestation_secret_key(self, key):
        if key:
            cipher = self.get_cipher()
            self.tradestation_secret_key = cipher.encrypt(key.encode()).decode()
        else:
            self.tradestation_secret_key = ""
    
    def get_tradestation_secret_key(self):
        if self.tradestation_secret_key:
            cipher = self.get_cipher()
            return cipher.decrypt(self.tradestation_secret_key.encode()).decode()
        return ""

class ActiveStrategy(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    strategy_name = db.Column(db.String(100), nullable=False)
    symbols = db.Column(db.Text, nullable=False)  # Comma-separated symbols
    timeframe = db.Column(db.String(10), nullable=False)  # '4h', '1d', '1mo'
    parameters = db.Column(db.Text)  # JSON string of parameters
    trade_amount = db.Column(db.Float, nullable=False)
    balance_type = db.Column(db.String(20), nullable=False)  # 'fixed' or 'percentage'
    is_active = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_parameters(self):
        if self.parameters:
            return json.loads(self.parameters)
        return {}
    
    def set_parameters(self, params_dict):
        self.parameters = json.dumps(params_dict)
    
    def get_symbols_list(self):
        return [symbol.strip().upper() for symbol in self.symbols.split(',') if symbol.strip()]

class Trade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    strategy_id = db.Column(db.Integer, db.ForeignKey('active_strategy.id'), nullable=False)
    symbol = db.Column(db.String(20), nullable=False)
    action = db.Column(db.String(10), nullable=False)  # 'BUY' or 'SELL'
    quantity = db.Column(db.Float, nullable=False)
    price = db.Column(db.Float, nullable=False)
    trade_amount = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    order_id = db.Column(db.String(100))
    status = db.Column(db.String(20), default='PENDING')  # PENDING, FILLED, CANCELLED, FAILED
    pnl = db.Column(db.Float, default=0.0)
    
    strategy = db.relationship('ActiveStrategy', backref=db.backref('trades', lazy=True))

class TradingLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    level = db.Column(db.String(20), nullable=False)  # INFO, WARNING, ERROR
    message = db.Column(db.Text, nullable=False)
    strategy_name = db.Column(db.String(100))
    symbol = db.Column(db.String(20))
