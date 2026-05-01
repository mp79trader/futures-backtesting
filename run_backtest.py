"""
Script principal para ejecutar backtests de estrategias de futuros
"""
from backtesting import Backtest
from utils.data_loader import download_futures_data, load_csv_data
from utils.futures_config import get_contract_specs, calculate_commission
from utils.auto_data_manager import AutoDataManager, get_latest_data
import sys
import os
import importlib
from pathlib import Path

def run_backtest(
    symbol: str = 'MNQ',
    start_date: str = None,  # None = usar máximo disponible
    end_date: str = None,    # None = usar hasta hoy
    interval: str = '5m',
    initial_cash: float = 10000,
    commission_pct: float = 0.0,
    use_auto_data: bool = True,  # Usar sistema automático
    strategy_name: str = 'DynoBreakStrategy'  # Nombre de la estrategia a usar
):
    """
    Ejecuta un backtest completo
    
    Args:
        symbol: Símbolo del futuro (MNQ, MES, NQ, ES)
        start_date: Fecha de inicio
        end_date: Fecha de fin
        interval: Timeframe (1m, 5m, 15m, 30m, 1h)
        initial_cash: Capital inicial
        commission_pct: Comisión en porcentaje
        use_saved_data: Usar datos guardados en CSV
    """
    
    # Cargar estrategia dinámicamente
    try:
        StrategyClass = load_strategy(strategy_name)
    except Exception as e:
        print(f"❌ Error al cargar estrategia '{strategy_name}': {e}")
        print("\nEstrategias disponibles:")
        list_strategies()
        return None, None
    
    print("=" * 60)
    print(f"BACKTEST: {symbol} | {interval} | {strategy_name}")
    if start_date and end_date:
        print(f"Período: {start_date} - {end_date}")
    else:
        print("Período: MÁXIMO DISPONIBLE")
    print("=" * 60)
    
    # Obtener especificaciones del contrato
    specs = get_contract_specs(symbol)
    print(f"\nContrato: {specs['name']}")
    print(f"Point Value: ${specs['point_value']}")
    print(f"Commission: ${specs['commission']} por lado")
    
    # Cargar datos usando el sistema automático
    if use_auto_data:
        print("\n🔄 Usando sistema automático de datos...")
        data = get_latest_data(symbol, interval, verbose=True)
        
        if data is None:
            print("❌ No se pudieron obtener datos")
            return None, None
        
        # Filtrar por fechas si se especifican
        if start_date:
            data = data[data.index >= start_date]
        if end_date:
            data = data[data.index <= end_date]
    else:
        # Método antiguo (manual)
        if not start_date or not end_date:
            print("❌ Debes especificar start_date y end_date si no usas auto_data")
            return None, None
        data = download_futures_data(specs['symbol'], start_date, end_date, interval)
    
    print(f"Datos cargados: {len(data)} barras")
    print(f"Período: {data.index[0]} a {data.index[-1]}")
    
    # Configurar backtest
    # Para futuros, usamos margin y hedging
    bt = Backtest(
        data,
        StrategyClass,  # Usar la estrategia cargada dinámicamente
        cash=initial_cash,
        commission=commission_pct,
        exclusive_orders=True,
        trade_on_close=False,
        hedging=False,
        margin=0.05  # 5% de margen para futuros
    )
    
    # Ejecutar backtest
    print("\n" + "=" * 60)
    print("EJECUTANDO BACKTEST...")
    print("=" * 60)
    
    stats = bt.run()
    
    # Mostrar resultados
    print("\n" + "=" * 60)
    print("RESULTADOS")
    print("=" * 60)
    print(f"\nReturn: {stats['Return [%]']:.2f}%")
    print(f"Sharpe Ratio: {stats['Sharpe Ratio']:.2f}")
    print(f"Max Drawdown: {stats['Max. Drawdown [%]']:.2f}%")
    print(f"Win Rate: {stats['Win Rate [%]']:.2f}%")
    print(f"Total Trades: {stats['# Trades']}")
    print(f"Avg Trade: {stats['Avg. Trade [%]']:.2f}%")
    print(f"Best Trade: {stats['Best Trade [%]']:.2f}%")
    print(f"Worst Trade: {stats['Worst Trade [%]']:.2f}%")
    
    # Calcular métricas adicionales
    if stats['# Trades'] > 0:
        avg_win = stats.get('Avg. Win [%]', 0)
        avg_loss = stats.get('Avg. Loss [%]', 0)
        if avg_loss != 0:
            profit_factor = abs(avg_win / avg_loss)
            print(f"Profit Factor: {profit_factor:.2f}")
    
    # Guardar resultados
    os.makedirs('results', exist_ok=True)
    results_file = f"results/{symbol}_{interval}_{start_date}_{end_date}_results.html"
    bt.plot(filename=results_file, open_browser=False)
    print(f"\n✓ Gráfico guardado en: {results_file}")
    
    # Guardar estadísticas
    stats_file = f"results/{symbol}_{interval}_{start_date}_{end_date}_stats.txt"
    with open(stats_file, 'w') as f:
        f.write(str(stats))
    print(f"✓ Estadísticas guardadas en: {stats_file}")
    
    return stats, bt

def load_strategy(strategy_name: str):
    """
    Carga una estrategia dinámicamente por nombre
    
    Args:
        strategy_name: Nombre de la clase de estrategia (ej: 'DynoBreakStrategy')
    
    Returns:
        Clase de estrategia
    """
    # Buscar en todos los archivos de strategies/
    strategies_dir = Path('strategies')
    
    for strategy_file in strategies_dir.glob('*_strategy.py'):
        module_name = f"strategies.{strategy_file.stem}"
        try:
            module = importlib.import_module(module_name)
            if hasattr(module, strategy_name):
                return getattr(module, strategy_name)
        except Exception as e:
            continue
    
    raise ValueError(f"Estrategia '{strategy_name}' no encontrada")

def list_strategies():
    """Lista todas las estrategias disponibles"""
    strategies_dir = Path('strategies')
    print("\n📋 Estrategias disponibles:\n")
    
    found = False
    for strategy_file in strategies_dir.glob('*_strategy.py'):
        if strategy_file.stem == '__init__':
            continue
        
        module_name = f"strategies.{strategy_file.stem}"
        try:
            module = importlib.import_module(module_name)
            # Buscar clases que heredan de Strategy
            for name in dir(module):
                obj = getattr(module, name)
                if isinstance(obj, type) and name.endswith('Strategy'):
                    print(f"  ✓ {name}")
                    print(f"    Archivo: {strategy_file.name}")
                    found = True
        except Exception as e:
            print(f"  ✗ Error en {strategy_file.name}: {e}")
    
    if not found:
        print("  No se encontraron estrategias")
    print()

def optimize_strategy(
    symbol: str = 'MNQ',
    start_date: str = '2024-01-01',
    end_date: str = '2024-11-01',
    interval: str = '5m',
    initial_cash: float = 10000,
    strategy_name: str = 'DynoBreakStrategy'
):
    """
    Optimiza parámetros de la estrategia
    """
    print("=" * 60)
    print(f"OPTIMIZACIÓN: {symbol} | {interval}")
    print("=" * 60)
    
    # Cargar estrategia
    StrategyClass = load_strategy(strategy_name)
    
    # Cargar datos
    specs = get_contract_specs(symbol)
    data = download_futures_data(specs['symbol'], start_date, end_date, interval, save_csv=False)
    
    bt = Backtest(data, StrategyClass, cash=initial_cash, commission=0.0)
    
    # Definir rangos de optimización
    print("\nOptimizando parámetros...")
    stats = bt.optimize(
        fast_ema=range(5, 15, 2),
        slow_ema=range(15, 30, 3),
        atr_multiplier=[1.5, 1.8, 2.0, 2.5],
        min_risk_reward=[1.5, 2.0, 2.5],
        maximize='Sharpe Ratio',
        constraint=lambda p: p.fast_ema < p.slow_ema
    )
    
    print("\n" + "=" * 60)
    print("MEJORES PARÁMETROS")
    print("=" * 60)
    print(f"Fast EMA: {stats._strategy.fast_ema}")
    print(f"Slow EMA: {stats._strategy.slow_ema}")
    print(f"ATR Multiplier: {stats._strategy.atr_multiplier}")
    print(f"Min R:R: {stats._strategy.min_risk_reward}")
    print(f"\nSharpe Ratio: {stats['Sharpe Ratio']:.2f}")
    print(f"Return: {stats['Return [%]']:.2f}%")
    
    return stats

if __name__ == '__main__':
    # Ejemplo de uso
    print("\n🚀 FUTURES BACKTESTING SYSTEM\n")
    
    # Backtest con datos automáticos (MÁXIMO DISPONIBLE)
    stats, bt = run_backtest(
        symbol='MNQ',        # Cambiar a MES, NQ, ES según necesites
        interval='5m',       # 1m, 5m, 15m, 30m, 1h
        initial_cash=10000,
        use_auto_data=True   # Descarga automática del máximo disponible
    )
    
    # O especificar fechas concretas:
    # stats, bt = run_backtest(
    #     symbol='MES',
    #     start_date='2024-10-01',
    #     end_date='2024-11-01',
    #     interval='15m',
    #     use_auto_data=True
    # )
    
    # Descomentar para optimización
    # optimize_stats = optimize_strategy(
    #     symbol='MNQ',
    #     interval='5m'
    # )
