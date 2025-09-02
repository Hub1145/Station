from flask import render_template, request, redirect, url_for, session, flash, jsonify
import json
import os
from app import app, db
from models import Settings, ActiveStrategy, Trade, TradingLog
from api_clients import TradeStationClient, MarketAuxClient
from strategies import AVAILABLE_STRATEGIES
from utils import load_config, log_trading_action

def load_admin_config():
    """Load admin configuration from config.json"""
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

def is_authenticated():
    """Check if user is authenticated"""
    return 'user_id' in session

@app.before_request
def require_login():
    """Require login for all routes except login and static files"""
    allowed_routes = ['login', 'static']
    if request.endpoint not in allowed_routes and not is_authenticated():
        return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        config = load_admin_config()
        
        if (username == config['admin_user'] and 
            password == config['admin_password']):
            session['user_id'] = username
            session.permanent = True
            app.permanent_session_lifetime = app.permanent_session_lifetime or 604800  # 7 days
            flash('Successfully logged in!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Please try again.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Successfully logged out!', 'success')
    return redirect(url_for('login'))

@app.route('/')
def dashboard():
    """Main dashboard showing active strategies and performance"""
    settings = Settings.query.first()
    active_strategies = ActiveStrategy.query.filter_by(is_active=True).all()
    
    # Calculate recent trades for performance display
    recent_trades = Trade.query.order_by(Trade.timestamp.desc()).limit(10).all()
    
    # Get news feed for active symbols
    news_articles = []
    if active_strategies:
        symbols = set()
        for strategy in active_strategies:
            symbols.update(strategy.get_symbols_list())
        
        config = load_admin_config()
        if config.get('marketaux_api_key'):
            marketaux_client = MarketAuxClient(config['marketaux_api_key'])
            news_articles = marketaux_client.get_news_for_symbols(list(symbols)[:10])
    
    profit_percentage = 0
    if settings and settings.profit_goal > 0:
        profit_percentage = (settings.current_profit / settings.profit_goal) * 100
    
    return render_template('dashboard.html',
                         active_strategies=active_strategies,
                         recent_trades=recent_trades,
                         news_articles=news_articles,
                         settings=settings,
                         profit_percentage=profit_percentage)

@app.route('/strategies', methods=['GET', 'POST'])
def strategies():
    """Strategy management page"""
    if request.method == 'POST':
        strategy_name = request.form.get('strategy_name')
        symbols = request.form.get('symbols', '')
        timeframe = request.form.get('timeframe')
        trade_amount = float(request.form.get('trade_amount', 0))
        balance_type = request.form.get('balance_type')
        
        # Get strategy-specific parameters
        parameters = {}
        for key, value in request.form.items():
            if key.startswith('param_'):
                param_name = key.replace('param_', '')
                try:
                    parameters[param_name] = float(value)
                except ValueError:
                    parameters[param_name] = value
        
        # Check if strategy already exists
        existing_strategy = ActiveStrategy.query.filter_by(strategy_name=strategy_name).first()
        
        if existing_strategy:
            # Update existing strategy
            existing_strategy.symbols = symbols
            existing_strategy.timeframe = timeframe
            existing_strategy.trade_amount = trade_amount
            existing_strategy.balance_type = balance_type
            existing_strategy.set_parameters(parameters)
            existing_strategy.is_active = True
        else:
            # Create new strategy
            new_strategy = ActiveStrategy()
            new_strategy.strategy_name = strategy_name
            new_strategy.symbols = symbols
            new_strategy.timeframe = timeframe
            new_strategy.trade_amount = trade_amount
            new_strategy.balance_type = balance_type
            new_strategy.is_active = True
            new_strategy.set_parameters(parameters)
            db.session.add(new_strategy)
        
        db.session.commit()
        log_trading_action('INFO', f'Strategy {strategy_name} activated/updated', strategy_name)
        flash(f'Strategy "{strategy_name}" has been activated!', 'success')
        return redirect(url_for('strategies'))
    
    active_strategies = ActiveStrategy.query.all()
    return render_template('strategies.html', 
                         available_strategies=AVAILABLE_STRATEGIES,
                         active_strategies=active_strategies)

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    """Settings page for API keys and profit goals"""
    settings_obj = Settings.query.first()
    
    if request.method == 'POST':
        tradestation_api_key = request.form.get('tradestation_api_key')
        tradestation_secret_key = request.form.get('tradestation_secret_key')
        profit_goal = float(request.form.get('profit_goal', 0))
        
        if settings_obj:
            if tradestation_api_key:
                settings_obj.set_tradestation_api_key(tradestation_api_key)
            if tradestation_secret_key:
                settings_obj.set_tradestation_secret_key(tradestation_secret_key)
            settings_obj.profit_goal = profit_goal
        else:
            settings_obj = Settings(profit_goal=profit_goal)
            if tradestation_api_key:
                settings_obj.set_tradestation_api_key(tradestation_api_key)
            if tradestation_secret_key:
                settings_obj.set_tradestation_secret_key(tradestation_secret_key)
            db.session.add(settings_obj)
        
        db.session.commit()
        flash('Settings updated successfully!', 'success')
        return redirect(url_for('settings'))
    
    return render_template('settings.html', settings=settings_obj)

@app.route('/charts')
def charts():
    """Charts page for strategy-based visualization"""
    active_strategies = ActiveStrategy.query.filter_by(is_active=True).all()
    
    return render_template('charts.html', active_strategies=active_strategies)

@app.route('/api/tradestation/symbols')
def api_tradestation_symbols():
    """API endpoint to fetch tradable symbols from TradeStation"""
    try:
        settings = Settings.query.first()
        if not settings:
            return jsonify({'error': 'TradeStation API keys not configured'}), 400
        
        api_key = settings.get_tradestation_api_key()
        secret_key = settings.get_tradestation_secret_key()
        
        if not api_key or not secret_key:
            return jsonify({'error': 'TradeStation API keys not configured'}), 400
        
        client = TradeStationClient(api_key, secret_key)
        symbols = client.get_symbols()
        
        return jsonify(symbols)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chart_data')
def api_chart_data():
    """API endpoint to fetch chart data with strategy-based indicators"""
    try:
        symbol = request.args.get('symbol')
        strategy_id = request.args.get('strategy_id')
        
        if not symbol or not strategy_id:
            return jsonify({'error': 'Symbol and strategy_id are required'}), 400
        
        # Get the strategy to use its parameters
        strategy = ActiveStrategy.query.get(strategy_id)
        if not strategy:
            return jsonify({'error': 'Strategy not found'}), 404
        
        settings = Settings.query.first()
        if not settings:
            return jsonify({'error': 'TradeStation API keys not configured'}), 400
        
        api_key = settings.get_tradestation_api_key()
        secret_key = settings.get_tradestation_secret_key()
        
        if not api_key or not secret_key:
            return jsonify({'error': 'TradeStation API keys not configured'}), 400
        
        client = TradeStationClient(api_key, secret_key)
        chart_data = client.get_chart_data(symbol, strategy.timeframe)
        
        if not chart_data:
            return jsonify({'error': 'Failed to fetch chart data'}), 400
        
        # Add strategy-specific parameters
        chart_data['strategy'] = {
            'name': strategy.strategy_name,
            'parameters': strategy.get_parameters(),
            'timeframe': strategy.timeframe
        }
        
        return jsonify(chart_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/strategy/<int:strategy_id>/toggle', methods=['POST'])
def toggle_strategy(strategy_id):
    """Toggle strategy active status"""
    try:
        strategy = ActiveStrategy.query.get_or_404(strategy_id)
        strategy.is_active = not strategy.is_active
        db.session.commit()
        
        status = 'activated' if strategy.is_active else 'deactivated'
        log_trading_action('INFO', f'Strategy {strategy.strategy_name} {status}', strategy.strategy_name)
        
        return jsonify({'success': True, 'is_active': strategy.is_active})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found_error(error):
    return render_template('base.html', error='Page not found'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('base.html', error='Internal server error'), 500
