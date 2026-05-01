"""
Configuración específica para futuros de índices (MNQ y MES)
"""

# Especificaciones de contratos
FUTURES_SPECS = {
    'MNQ': {  # Micro E-mini Nasdaq-100
        'name': 'Micro E-mini Nasdaq-100',
        'symbol': 'NQ=F',  # Yahoo Finance
        'tick_size': 0.25,
        'tick_value': 0.50,  # $0.50 por tick
        'point_value': 2.0,  # $2 por punto
        'margin': 1500,  # Margen aproximado
        'commission': 0.50,  # Por lado
        'min_move': 0.25,
    },
    'MES': {  # Micro E-mini S&P 500
        'name': 'Micro E-mini S&P 500',
        'symbol': 'ES=F',  # Yahoo Finance
        'tick_size': 0.25,
        'tick_value': 1.25,  # $1.25 por tick
        'point_value': 5.0,  # $5 por punto
        'margin': 1200,  # Margen aproximado
        'commission': 0.50,  # Por lado
        'min_move': 0.25,
    },
    'NQ': {  # E-mini Nasdaq-100 (full size)
        'name': 'E-mini Nasdaq-100',
        'symbol': 'NQ=F',
        'tick_size': 0.25,
        'tick_value': 5.0,
        'point_value': 20.0,
        'margin': 15000,
        'commission': 2.50,
        'min_move': 0.25,
    },
    'ES': {  # E-mini S&P 500 (full size)
        'name': 'E-mini S&P 500',
        'symbol': 'ES=F',
        'tick_size': 0.25,
        'tick_value': 12.5,
        'point_value': 50.0,
        'margin': 12000,
        'commission': 2.50,
        'min_move': 0.25,
    }
}

# Horarios de trading (hora de Chicago - CME)
TRADING_HOURS = {
    'regular': {
        'start': '08:30',
        'end': '15:00'
    },
    'extended': {
        'start': '17:00',  # Domingo
        'end': '16:00'     # Viernes
    }
}

# Configuración de cuenta
DEFAULT_ACCOUNT = {
    'initial_cash': 10000,
    'max_daily_loss': 300,
    'daily_profit_target': 450,
    'max_daily_trades': 8,
    'risk_per_trade_pct': 1.2,
}

def get_contract_specs(symbol: str) -> dict:
    """Obtiene las especificaciones del contrato"""
    symbol = symbol.upper()
    if symbol not in FUTURES_SPECS:
        raise ValueError(f"Symbol {symbol} not found. Available: {list(FUTURES_SPECS.keys())}")
    return FUTURES_SPECS[symbol]

def calculate_position_value(symbol: str, price: float, contracts: int = 1) -> float:
    """Calcula el valor de la posición"""
    specs = get_contract_specs(symbol)
    return price * specs['point_value'] * contracts

def calculate_pnl(symbol: str, entry_price: float, exit_price: float, 
                  contracts: int = 1, is_long: bool = True) -> float:
    """Calcula el P&L de una operación"""
    specs = get_contract_specs(symbol)
    price_diff = exit_price - entry_price if is_long else entry_price - exit_price
    return price_diff * specs['point_value'] * contracts

def calculate_commission(symbol: str, contracts: int = 1) -> float:
    """Calcula la comisión total (entrada + salida)"""
    specs = get_contract_specs(symbol)
    return specs['commission'] * 2 * contracts  # Round trip
