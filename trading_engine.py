import logging
from datetime import datetime, timedelta
from app import app, db
from models import Settings, ActiveStrategy, Trade, TradingLog
from api_clients import TradeStationClient
from strategies import execute_strategy
from utils import log_trading_action

def trade_cycle():
    """Main trading cycle function called by scheduler"""
    with app.app_context():
        try:
            log_trading_action('INFO', 'Starting trading cycle')
            
            # Get settings
            settings = Settings.query.first()
            if not settings:
                log_trading_action('WARNING', 'No settings configured, skipping trading cycle')
                return
            
            # Get API keys
            api_key = settings.get_tradestation_api_key()
            secret_key = settings.get_tradestation_secret_key()
            
            if not api_key or not secret_key:
                log_trading_action('WARNING', 'TradeStation API keys not configured, skipping trading cycle')
                return
            
            # Initialize TradeStation client
            ts_client = TradeStationClient(api_key, secret_key)
            
            # Get all active strategies
            active_strategies = ActiveStrategy.query.filter_by(is_active=True).all()
            
            if not active_strategies:
                log_trading_action('INFO', 'No active strategies found')
                return
            
            log_trading_action('INFO', f'Processing {len(active_strategies)} active strategies')
            
            for strategy in active_strategies:
                try:
                    process_strategy(strategy, ts_client, settings)
                except Exception as e:
                    log_trading_action('ERROR', f'Error processing strategy {strategy.strategy_name}: {str(e)}', strategy.strategy_name)
            
            log_trading_action('INFO', 'Trading cycle completed')
            
        except Exception as e:
            log_trading_action('ERROR', f'Error in trading cycle: {str(e)}')

def process_strategy(strategy, ts_client, settings):
    """Process a single strategy"""
    symbols = strategy.get_symbols_list()
    parameters = strategy.get_parameters()
    
    log_trading_action('INFO', f'Processing strategy {strategy.strategy_name} for symbols: {", ".join(symbols)}', strategy.strategy_name)
    
    for symbol in symbols:
        try:
            # Get market data
            market_data = ts_client.get_market_data(symbol, strategy.timeframe)
            if not market_data:
                log_trading_action('WARNING', f'No market data for {symbol}', strategy.strategy_name, symbol)
                continue
            
            # Apply market filters
            if not passes_market_filters(market_data, symbol, ts_client):
                log_trading_action('INFO', f'{symbol} filtered out by market filters', strategy.strategy_name, symbol)
                continue
            
            # Execute strategy logic
            signal = execute_strategy(strategy.strategy_name, market_data, parameters)
            
            if signal:
                execute_trade_signal(strategy, symbol, signal, ts_client, settings, market_data)
            
        except Exception as e:
            log_trading_action('ERROR', f'Error processing {symbol} for strategy {strategy.strategy_name}: {str(e)}', strategy.strategy_name, symbol)

def passes_market_filters(market_data, symbol, ts_client):
    """Apply market filters: Market Cap, Price, Volume"""
    try:
        current_price = market_data['current_price']
        current_volume = market_data['current_volume']
        
        # Price filter: between $1 and $1000
        if current_price < 1.0 or current_price > 1000.0:
            return False
        
        # Volume filter: minimum average volume of 100,000
        if current_volume < 100000:
            return False
        
        # Market cap filter could be added here if available from API
        
        return True
    except Exception as e:
        logging.error(f'Error applying market filters for {symbol}: {str(e)}')
        return False

def execute_trade_signal(strategy, symbol, signal, ts_client, settings, market_data):
    """Execute a trade signal"""
    try:
        current_price = market_data['current_price']
        
        # Calculate trade amount
        if strategy.balance_type == 'percentage':
            account_balance = ts_client.get_account_balance()
            trade_value = account_balance * (strategy.trade_amount / 100.0)
        else:
            trade_value = strategy.trade_amount
        
        # Calculate quantity
        quantity = trade_value / current_price
        
        # Check for existing positions
        existing_position = get_existing_position(strategy.id, symbol)
        
        if signal['action'] == 'BUY' and not existing_position:
            # Execute buy order
            order_result = ts_client.place_order(symbol, 'BUY', quantity, current_price)
            
            if order_result['success']:
                # Record trade
                trade = Trade()
                trade.strategy_id = strategy.id
                trade.symbol = symbol
                trade.action = 'BUY'
                trade.quantity = quantity
                trade.price = current_price
                trade.trade_amount = trade_value
                trade.order_id = order_result.get('order_id')
                trade.status = 'PENDING'
                db.session.add(trade)
                db.session.commit()
                
                log_trading_action('INFO', f'BUY order placed for {symbol}: {quantity} shares at ${current_price}', strategy.strategy_name, symbol)
            else:
                log_trading_action('ERROR', f'Failed to place BUY order for {symbol}: {order_result.get("error")}', strategy.strategy_name, symbol)
        
        elif signal['action'] == 'SELL' and existing_position:
            # Execute sell order
            order_result = ts_client.place_order(symbol, 'SELL', existing_position['quantity'], current_price)
            
            if order_result['success']:
                # Calculate P&L
                buy_price = existing_position['avg_price']
                pnl = (current_price - buy_price) * existing_position['quantity']
                
                # Record trade
                trade = Trade()
                trade.strategy_id = strategy.id
                trade.symbol = symbol
                trade.action = 'SELL'
                trade.quantity = existing_position['quantity']
                trade.price = current_price
                trade.trade_amount = current_price * existing_position['quantity']
                trade.order_id = order_result.get('order_id')
                trade.status = 'PENDING'
                trade.pnl = pnl
                db.session.add(trade)
                
                # Update current profit
                settings.current_profit += pnl
                db.session.commit()
                
                log_trading_action('INFO', f'SELL order placed for {symbol}: {existing_position["quantity"]} shares at ${current_price}, P&L: ${pnl:.2f}', strategy.strategy_name, symbol)
            else:
                log_trading_action('ERROR', f'Failed to place SELL order for {symbol}: {order_result.get("error")}', strategy.strategy_name, symbol)
    
    except Exception as e:
        log_trading_action('ERROR', f'Error executing trade signal for {symbol}: {str(e)}', strategy.strategy_name, symbol)

def get_existing_position(strategy_id, symbol):
    """Get existing position for a symbol and strategy"""
    # Check for open BUY orders that haven't been sold yet
    buy_trades = Trade.query.filter_by(
        strategy_id=strategy_id,
        symbol=symbol,
        action='BUY',
        status='FILLED'
    ).all()
    
    sell_trades = Trade.query.filter_by(
        strategy_id=strategy_id,
        symbol=symbol,
        action='SELL',
        status='FILLED'
    ).all()
    
    total_bought = sum(trade.quantity for trade in buy_trades)
    total_sold = sum(trade.quantity for trade in sell_trades)
    
    if total_bought > total_sold:
        avg_price = sum(trade.price * trade.quantity for trade in buy_trades) / total_bought
        return {
            'quantity': total_bought - total_sold,
            'avg_price': avg_price
        }
    
    return None
