"""
Script de prueba rápida para validar la instalación
"""
from run_backtest import run_backtest
import sys

def quick_test():
    """Ejecuta un backtest rápido de 7 días"""
    print("\n" + "="*60)
    print("QUICK TEST - DynoBreak Strategy")
    print("="*60)
    print("\nEsto descargará datos de los últimos 7 días y ejecutará")
    print("un backtest rápido para validar que todo funciona.\n")
    
    try:
        # Usar fechas muy recientes (últimos 5 días)
        from datetime import datetime, timedelta
        end_date = datetime.now()
        start_date = end_date - timedelta(days=5)
        
        stats, bt = run_backtest(
            symbol='MNQ',
            start_date=start_date.strftime('%Y-%m-%d'),
            end_date=end_date.strftime('%Y-%m-%d'),
            interval='5m',
            initial_cash=10000,
            use_saved_data=False
        )
        
        print("\n" + "="*60)
        print("✅ TEST EXITOSO")
        print("="*60)
        print("\nEl sistema está funcionando correctamente.")
        print("Revisa la carpeta 'results/' para ver los gráficos.")
        print("\nPróximos pasos:")
        print("1. Edita run_backtest.py para cambiar fechas/parámetros")
        print("2. Prueba con diferentes timeframes (1m, 5m, 15m)")
        print("3. Optimiza parámetros con optimize_strategy()")
        print("4. Crea tus propias estrategias en strategies/")
        
    except Exception as e:
        print("\n" + "="*60)
        print("❌ ERROR")
        print("="*60)
        print(f"\n{str(e)}")
        print("\nAsegúrate de haber instalado las dependencias:")
        print("pip install -r requirements.txt")
        sys.exit(1)

if __name__ == '__main__':
    quick_test()
