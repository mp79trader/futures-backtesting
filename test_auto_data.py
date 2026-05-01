"""
Script de prueba del sistema automático de datos
"""
from utils.auto_data_manager import AutoDataManager, get_latest_data

def test_auto_download():
    """Prueba la descarga automática"""
    print("\n" + "="*60)
    print("TEST: DESCARGA AUTOMÁTICA DE DATOS")
    print("="*60)
    
    # Probar con MNQ 5m
    print("\n1. Descargando MNQ 5m (máximo disponible)...")
    data_mnq = get_latest_data('MNQ', '5m')
    
    if data_mnq is not None:
        print(f"✓ MNQ: {len(data_mnq)} registros")
        print(f"  Desde: {data_mnq.index[0]}")
        print(f"  Hasta: {data_mnq.index[-1]}")
    
    # Probar con MES 15m
    print("\n2. Descargando MES 15m (máximo disponible)...")
    data_mes = get_latest_data('MES', '15m')
    
    if data_mes is not None:
        print(f"✓ MES: {len(data_mes)} registros")
        print(f"  Desde: {data_mes.index[0]}")
        print(f"  Hasta: {data_mes.index[-1]}")
    
    # Segunda llamada (debe usar caché)
    print("\n3. Segunda llamada a MNQ 5m (debe usar caché)...")
    data_mnq2 = get_latest_data('MNQ', '5m')
    
    print("\n" + "="*60)
    print("✓ TEST COMPLETADO")
    print("="*60)

def test_manager_features():
    """Prueba características del manager"""
    print("\n" + "="*60)
    print("TEST: CARACTERÍSTICAS DEL MANAGER")
    print("="*60)
    
    manager = AutoDataManager()
    
    # Descargar varios símbolos
    print("\n1. Descargando múltiples símbolos...")
    manager.get_data('MNQ', '5m')
    manager.get_data('MNQ', '15m')
    manager.get_data('MES', '5m')
    
    # Mostrar información
    print("\n2. Información de datos disponibles:")
    manager.get_info()
    
    # Actualizar todos
    print("\n3. Actualizando todos los datos...")
    manager.update_all(verbose=True)
    
    print("\n" + "="*60)
    print("✓ TEST COMPLETADO")
    print("="*60)

def test_intervals():
    """Prueba diferentes intervalos"""
    print("\n" + "="*60)
    print("TEST: DIFERENTES INTERVALOS")
    print("="*60)
    
    intervals = ['1m', '5m', '15m', '30m', '1h']
    
    for interval in intervals:
        print(f"\nProbando {interval}...")
        data = get_latest_data('MNQ', interval, verbose=False)
        if data is not None:
            days = (data.index[-1] - data.index[0]).days
            print(f"  ✓ {interval}: {len(data)} registros ({days} días)")
        else:
            print(f"  ✗ {interval}: Error")
    
    print("\n" + "="*60)
    print("✓ TEST COMPLETADO")
    print("="*60)

if __name__ == '__main__':
    print("\n🚀 SISTEMA AUTOMÁTICO DE DATOS - TESTS\n")
    
    # Ejecutar tests
    test_auto_download()
    
    # Descomentar para más tests
    # test_manager_features()
    # test_intervals()
    
    print("\n✅ Todos los tests completados")
    print("\nAhora puedes usar:")
    print("  - get_latest_data('MNQ', '5m')  # Descarga automática")
    print("  - run_backtest(symbol='MNQ')    # Backtest automático")
