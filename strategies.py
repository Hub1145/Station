from utils import calculate_sma, calculate_ema, calculate_rsi
import logging

# Available trading strategies configuration
AVAILABLE_STRATEGIES = {
    'wedge_breakout': {
        'name': 'Wedge Breakout',
        'description': 'Identifies wedge patterns and trades breakouts',
        'parameters': {
            'volume_threshold': {'type': 'float', 'default': 1.5, 'label': 'Volume Threshold Multiplier'},
            'breakout_percentage': {'type': 'float', 'default': 2.0, 'label': 'Breakout Percentage'},
            'lookback_period': {'type': 'int', 'default': 20, 'label': 'Lookback Period'}
        }
    },
    'oversold_pattern': {
        'name': 'Oversold Chart Pattern',
        'description': 'Buys oversold stocks with strong fundamentals',
        'parameters': {
            'rsi_oversold': {'type': 'float', 'default': 30.0, 'label': 'RSI Oversold Level'},
            'rsi_period': {'type': 'int', 'default': 14, 'label': 'RSI Period'},
            'volume_confirmation': {'type': 'float', 'default': 1.2, 'label': 'Volume Confirmation Multiplier'}
        }
    },
    'longterm_downtrend_break': {
        'name': 'Long-term Downtrend Break',
        'description': 'Identifies breaks in long-term downtrends',
        'parameters': {
            'sma_long': {'type': 'int', 'default': 200, 'label': 'Long SMA Period'},
            'sma_short': {'type': 'int', 'default': 50, 'label': 'Short SMA Period'},
            'volume_threshold': {'type': 'float', 'default': 1.3, 'label': 'Volume Threshold'}
        }
    },
    'three_points_rule': {
        'name': '3 Points Rule',
        'description': 'Trades based on three-point reversal patterns',
        'parameters': {
            'ema_period': {'type': 'int', 'default': 8, 'label': 'EMA Period'},
            'price_threshold': {'type': 'float', 'default': 1.5, 'label': 'Price Threshold Percentage'},
            'confirmation_bars': {'type': 'int', 'default': 3, 'label': 'Confirmation Bars'}
        }
    }
}

def execute_strategy(strategy_name, market_data, parameters):
    """Execute a specific trading strategy"""
    try:
        if strategy_name == 'wedge_breakout':
            return wedge_breakout_strategy(market_data, parameters)
        elif strategy_name == 'oversold_pattern':
            return oversold_pattern_strategy(market_data, parameters)
        elif strategy_name == 'longterm_downtrend_break':
            return longterm_downtrend_break_strategy(market_data, parameters)
        elif strategy_name == 'three_points_rule':
            return three_points_rule_strategy(market_data, parameters)
        else:
            logging.warning(f"Unknown strategy: {strategy_name}")
            return None
    except Exception as e:
        logging.error(f"Error executing strategy {strategy_name}: {str(e)}")
        return None

def wedge_breakout_strategy(market_data, parameters):
    """Wedge Breakout Strategy Implementation"""
    try:
        # Extract parameters
        volume_threshold = parameters.get('volume_threshold', 1.5)
        breakout_percentage = parameters.get('breakout_percentage', 2.0)
        lookback_period = parameters.get('lookback_period', 20)
        
        # For this demo, we'll use simplified logic
        # In a real implementation, you would analyze price patterns for wedge formations
        
        current_price = market_data['current_price']
        current_volume = market_data['current_volume']
        
        # Mock wedge breakout detection
        # In reality, this would involve complex pattern recognition
        if current_volume > (1000000 * volume_threshold):
            # High volume suggests potential breakout
            # Additional logic would go here to confirm wedge pattern
            return {
                'action': 'BUY',
                'confidence': 0.7,
                'reason': 'Wedge breakout detected with high volume'
            }
        
        return None
    except Exception as e:
        logging.error(f"Error in wedge breakout strategy: {str(e)}")
        return None

def oversold_pattern_strategy(market_data, parameters):
    """Oversold Chart Pattern Strategy Implementation"""
    try:
        # Extract parameters
        rsi_oversold = parameters.get('rsi_oversold', 30.0)
        rsi_period = parameters.get('rsi_period', 14)
        volume_confirmation = parameters.get('volume_confirmation', 1.2)
        
        # For demo purposes, simulate RSI calculation
        # In reality, you would calculate RSI from historical price data
        mock_rsi = 25.0  # Simulated oversold RSI
        current_volume = market_data['current_volume']
        
        if mock_rsi < rsi_oversold and current_volume > (1000000 * volume_confirmation):
            return {
                'action': 'BUY',
                'confidence': 0.8,
                'reason': f'RSI oversold ({mock_rsi:.1f}) with volume confirmation'
            }
        
        # Check for exit conditions (RSI above 70)
        if mock_rsi > 70:
            return {
                'action': 'SELL',
                'confidence': 0.6,
                'reason': f'RSI overbought ({mock_rsi:.1f}), taking profits'
            }
        
        return None
    except Exception as e:
        logging.error(f"Error in oversold pattern strategy: {str(e)}")
        return None

def longterm_downtrend_break_strategy(market_data, parameters):
    """Long-term Downtrend Break Strategy Implementation"""
    try:
        # Extract parameters
        sma_long = parameters.get('sma_long', 200)
        sma_short = parameters.get('sma_short', 50)
        volume_threshold = parameters.get('volume_threshold', 1.3)
        
        current_price = market_data['current_price']
        current_volume = market_data['current_volume']
        
        # For demo purposes, simulate SMA values
        # In reality, you would calculate from historical price data
        mock_sma_200 = current_price * 0.95  # Simulated 200-day SMA below current price
        mock_sma_50 = current_price * 0.98   # Simulated 50-day SMA below current price
        
        # Check if price is breaking above long-term downtrend
        if (current_price > mock_sma_200 and 
            mock_sma_50 > mock_sma_200 and 
            current_volume > (1000000 * volume_threshold)):
            
            return {
                'action': 'BUY',
                'confidence': 0.75,
                'reason': 'Long-term downtrend break confirmed with volume'
            }
        
        return None
    except Exception as e:
        logging.error(f"Error in longterm downtrend break strategy: {str(e)}")
        return None

def three_points_rule_strategy(market_data, parameters):
    """3 Points Rule Strategy Implementation"""
    try:
        # Extract parameters
        ema_period = parameters.get('ema_period', 8)
        price_threshold = parameters.get('price_threshold', 1.5)
        confirmation_bars = parameters.get('confirmation_bars', 3)
        
        current_price = market_data['current_price']
        
        # For demo purposes, simulate EMA and pattern detection
        # In reality, you would analyze historical price data for three-point patterns
        mock_ema_8 = current_price * 0.99  # Simulated 8-period EMA
        
        # Simplified three-point rule: price above EMA with momentum
        if current_price > mock_ema_8 * (1 + price_threshold/100):
            return {
                'action': 'BUY',
                'confidence': 0.65,
                'reason': 'Three-point reversal pattern detected above EMA'
            }
        
        # Exit condition: price falls below EMA
        if current_price < mock_ema_8 * 0.98:
            return {
                'action': 'SELL',
                'confidence': 0.7,
                'reason': 'Price fell below EMA, exiting position'
            }
        
        return None
    except Exception as e:
        logging.error(f"Error in three points rule strategy: {str(e)}")
        return None
