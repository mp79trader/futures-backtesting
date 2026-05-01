"""
Script para ejecutar backtests de TODAS las estrategias disponibles
Compara resultados y muestra un ranking
"""
from run_backtest import run_backtest, list_strategies, load_strategy
from pathlib import Path
import importlib

def run_all_strategies(symbol='MNQ', interval='5m', initial_cash=10000):
    """
    Ejecuta todas las estrategias y compara resultados
    
    Args:
        symbol: Símbolo del futuro
        interval: Timeframe
        initial_cash: Capital inicial
    """
    print("\n" + "="*60)
    print("🏆 COMPARACIÓN DE TODAS LAS ESTRATEGIAS")
    print("="*60)
    
    # Encontrar todas las estrategias
    strategies_dir = Path('strategies')
    strategies = []
    
    for strategy_file in strategies_dir.glob('*_strategy.py'):
        if strategy_file.stem == '__init__':
            continue
        
        module_name = f"strategies.{strategy_file.stem}"
        try:
            module = importlib.import_module(module_name)
            for name in dir(module):
                obj = getattr(module, name)
                if isinstance(obj, type) and name.endswith('Strategy'):
                    strategies.append(name)
        except:
            continue
    
    if not strategies:
        print("\n❌ No se encontraron estrategias")
        return
    
    print(f"\n📋 Estrategias encontradas: {len(strategies)}")
    for s in strategies:
        print(f"  • {s}")
    
    print(f"\n🔄 Ejecutando backtests...")
    print(f"   Símbolo: {symbol}")
    print(f"   Intervalo: {interval}")
    print(f"   Capital: ${initial_cash:,.0f}")
    print()
    
    # Ejecutar cada estrategia
    results = []
    
    for i, strategy_name in enumerate(strategies, 1):
        print(f"\n{'='*60}")
        print(f"[{i}/{len(strategies)}] Probando: {strategy_name}")
        print(f"{'='*60}")
        
        try:
            stats, bt = run_backtest(
                symbol=symbol,
                interval=interval,
                initial_cash=initial_cash,
                strategy_name=strategy_name,
                use_auto_data=True
            )
            
            if stats is not None:
                results.append({
                    'strategy': strategy_name,
                    'return': stats['Return [%]'],
                    'sharpe': stats['Sharpe Ratio'],
                    'max_dd': stats['Max. Drawdown [%]'],
                    'win_rate': stats['Win Rate [%]'],
                    'trades': stats['# Trades'],
                    'stats': stats
                })
                print(f"\n✓ {strategy_name}: Return={stats['Return [%]']:.2f}%, Sharpe={stats['Sharpe Ratio']:.2f}")
        except Exception as e:
            print(f"\n✗ Error en {strategy_name}: {str(e)}")
    
    # Mostrar ranking
    if results:
        print("\n" + "="*60)
        print("🏆 RANKING DE ESTRATEGIAS")
        print("="*60)
        
        # Ordenar por Sharpe Ratio
        results_sorted = sorted(results, key=lambda x: x['sharpe'], reverse=True)
        
        print("\n📊 Por Sharpe Ratio:")
        print("-" * 60)
        for i, r in enumerate(results_sorted, 1):
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            print(f"{medal} {r['strategy']}")
            print(f"   Return: {r['return']:>7.2f}% | Sharpe: {r['sharpe']:>5.2f} | DD: {r['max_dd']:>6.2f}% | Win: {r['win_rate']:>5.1f}% | Trades: {r['trades']}")
        
        # Ordenar por Return
        results_sorted = sorted(results, key=lambda x: x['return'], reverse=True)
        
        print("\n💰 Por Retorno:")
        print("-" * 60)
        for i, r in enumerate(results_sorted, 1):
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            print(f"{medal} {r['strategy']}: {r['return']:.2f}%")
        
        # Mejor Win Rate
        results_sorted = sorted(results, key=lambda x: x['win_rate'], reverse=True)
        
        print("\n🎯 Por Win Rate:")
        print("-" * 60)
        for i, r in enumerate(results_sorted, 1):
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            print(f"{medal} {r['strategy']}: {r['win_rate']:.1f}%")
        
        print("\n" + "="*60)
        print("✅ COMPARACIÓN COMPLETADA")
        print("="*60)
        
        # Guardar resumen
        with open('results/comparison_summary.txt', 'w') as f:
            f.write("COMPARACIÓN DE ESTRATEGIAS\n")
            f.write("="*60 + "\n\n")
            f.write(f"Símbolo: {symbol}\n")
            f.write(f"Intervalo: {interval}\n")
            f.write(f"Capital: ${initial_cash:,.0f}\n\n")
            
            for r in sorted(results, key=lambda x: x['sharpe'], reverse=True):
                f.write(f"\n{r['strategy']}\n")
                f.write(f"  Return: {r['return']:.2f}%\n")
                f.write(f"  Sharpe: {r['sharpe']:.2f}\n")
                f.write(f"  Max DD: {r['max_dd']:.2f}%\n")
                f.write(f"  Win Rate: {r['win_rate']:.1f}%\n")
                f.write(f"  Trades: {r['trades']}\n")
        
        print("\n✓ Resumen guardado en: results/comparison_summary.txt")
    
    else:
        print("\n❌ No se pudieron ejecutar las estrategias")

if __name__ == '__main__':
    import sys
    
    # Parámetros por defecto
    symbol = sys.argv[1] if len(sys.argv) > 1 else 'MNQ'
    interval = sys.argv[2] if len(sys.argv) > 2 else '5m'
    
    print("\n🚀 COMPARADOR DE ESTRATEGIAS")
    print(f"\nUso: python run_all_strategies.py [SYMBOL] [INTERVAL]")
    print(f"Ejemplo: python run_all_strategies.py MES 15m\n")
    
    run_all_strategies(symbol=symbol, interval=interval)
