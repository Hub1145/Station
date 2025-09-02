# Trading Platform

## Overview

This is an algorithmic trading platform built with Flask that provides a web-based interface for automated trading strategies. The platform integrates with TradeStation's API for market data and order execution, allowing users to configure, monitor, and manage multiple trading strategies with real-time market analysis. The system features secure authentication, encrypted API key storage, profit tracking, and a comprehensive dashboard for monitoring trading activities.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Framework
- **Flask**: Web framework handling routing, session management, and API endpoints
- **SQLAlchemy**: ORM for database operations with declarative base model structure
- **APScheduler**: Background scheduler for automated trading cycle execution
- **Session-based Authentication**: Secure login with password hashing and persistent sessions

### Database Design
- **SQLite**: Local file-based database for development and single-user deployment
- **Core Tables**:
  - `Settings`: Stores encrypted TradeStation API keys and profit tracking data
  - `ActiveStrategy`: Configuration for each trading strategy instance
  - `Trade`: Historical trade records and execution details
  - `TradingLog`: System logs for debugging and monitoring
- **Security**: API keys encrypted using Fernet encryption before database storage

### Trading Engine Architecture
- **Strategy Pattern**: Modular strategy system with pluggable algorithms
- **Available Strategies**:
  - Wedge Breakout: Pattern recognition for wedge formations
  - Oversold Pattern: RSI-based oversold condition detection
  - Long-term Downtrend Break: Moving average crossover signals
  - 3 Points Rule: Three-point reversal pattern identification
- **Scheduled Execution**: Automated trading cycles run at configurable intervals
- **Risk Management**: Configurable position sizing and profit targets

### Frontend Architecture
- **Bootstrap 5**: Responsive dark theme UI framework
- **jQuery**: DOM manipulation and AJAX requests
- **LightweightCharts**: Real-time candlestick charts with technical indicators
- **Template Engine**: Jinja2 for server-side rendering
- **Component Structure**:
  - Dashboard: Profit tracking and system overview
  - Strategies: Strategy configuration and management
  - Charts: Market visualization with technical analysis
  - Settings: API configuration and system preferences

### Security Model
- **Authentication**: Hash-based password verification using bcrypt
- **Session Management**: Server-side sessions with configurable expiration
- **API Security**: Encrypted storage of sensitive credentials
- **Route Protection**: Login required for all protected endpoints

### Data Flow
1. User configures strategies through web interface
2. Background scheduler triggers trading cycles
3. Market data fetched from TradeStation API
4. Strategy algorithms analyze data and generate signals
5. Orders executed automatically based on strategy rules
6. Results logged to database and displayed on dashboard

## External Dependencies

### Market Data APIs
- **TradeStation API**: Primary data source for real-time market data, historical prices, and order execution
- **MarketAux API**: Secondary market data provider for news and fundamental data
- **SEC API**: Securities and Exchange Commission data for regulatory filings

### Technical Libraries
- **Cryptography (Fernet)**: Symmetric encryption for API key protection
- **Requests**: HTTP client for external API communications
- **APScheduler**: Task scheduling for automated trading operations
- **Werkzeug**: WSGI utilities and security helpers

### Frontend Dependencies
- **Bootstrap 5**: CSS framework with dark theme support
- **Font Awesome**: Icon library for UI elements
- **LightweightCharts**: Financial charting library for candlestick visualization
- **jQuery**: JavaScript library for DOM manipulation

### Development Tools
- **Flask-SQLAlchemy**: Database integration and ORM functionality
- **ProxyFix**: Middleware for handling proxy headers in deployment
- **Python Logging**: Built-in logging system for debugging and monitoring

### Configuration Management
- **JSON Config**: File-based configuration for admin credentials and API keys
- **Environment Variables**: Database URL and session secrets
- **Encrypted Settings**: User-configurable API keys stored with encryption