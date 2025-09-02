import json
import logging
from datetime import datetime
from app import db
from models import TradingLog

def load_config():
    """Load configuration from config.json"""
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "admin_user": "admin",
            "admin_password": "password",
            "marketaux_api_key": "",
            "sec_api_key": ""
        }

def log_trading_action(level, message, strategy_name=None, symbol=None):
    """Log trading actions to both database and console"""
    try:
        # Log to console
        logging.log(getattr(logging, level), message)
        
        # Log to database
        log_entry = TradingLog()
        log_entry.level = level
        log_entry.message = message
        log_entry.strategy_name = strategy_name
        log_entry.symbol = symbol
        db.session.add(log_entry)
        db.session.commit()
    except Exception as e:
        logging.error(f"Error logging trading action: {str(e)}")

def calculate_sma(prices, period):
    """Calculate Simple Moving Average"""
    if len(prices) < period:
        return None
    return sum(prices[-period:]) / period

def calculate_ema(prices, period):
    """Calculate Exponential Moving Average"""
    if len(prices) < period:
        return None
    
    multiplier = 2 / (period + 1)
    ema = prices[0]
    
    for price in prices[1:]:
        ema = (price * multiplier) + (ema * (1 - multiplier))
    
    return ema

def calculate_rsi(prices, period=14):
    """Calculate Relative Strength Index"""
    if len(prices) < period + 1:
        return None
    
    gains = []
    losses = []
    
    for i in range(1, len(prices)):
        change = prices[i] - prices[i-1]
        if change > 0:
            gains.append(change)
            losses.append(0)
        else:
            gains.append(0)
            losses.append(abs(change))
    
    if len(gains) < period:
        return None
    
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    
    if avg_loss == 0:
        return 100
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi

def format_currency(amount):
    """Format currency for display"""
    return f"${amount:,.2f}"

def format_percentage(value):
    """Format percentage for display"""
    return f"{value:.1f}%"
