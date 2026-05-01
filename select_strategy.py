"""
Script interactivo para seleccionar y ejecutar una estrategia
"""
from run_backtest import run_backtest, list_strategies

if __name__ == '__main__':
    import sys
    
    print("\n🎯 SELECTOR DE ESTRATEGIAS\n")
    
    # Si se pasa el nombre como argumento
    if len(sys.argv) > 1:
        strategy_name = sys.argv[1]
        symbol = sys.argv[2] if len(sys.argv) > 2 else 'MNQ'
        interval = sys.argv[3] if len(sys.argv) > 3 else '5m'
        
        print(f"Ejecutando: {strategy_name}")
        print(f"Símbolo: {symbol}")
        print(f"Intervalo: {interval}\n")
        
        run_backtest(
            symbol=symbol,
            interval=interval,
            strategy_name=strategy_name
        )
    else:
        # Mostrar estrategias disponibles
        list_strategies()
        
        print("Uso:")
        print("  python select_strategy.py <ESTRATEGIA> [SYMBOL] [INTERVAL]")
        print("\nEjemplos:")
        print("  python select_strategy.py DynoBreakStrategy")
        print("  python select_strategy.py DynoBreakStrategy MES 15m")
        print("  python select_strategy.py MiEstrategiaStrategy MNQ 5m")
