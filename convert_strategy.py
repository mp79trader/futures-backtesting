"""
Script para convertir estrategias MQL5 a Python
Uso: python convert_strategy.py <ruta_al_archivo.mq5>
"""
import sys
from pathlib import Path
from utils.mql5_to_python_converter import convert_mql5_strategy

def main():
    print("\n🔄 CONVERTIDOR MQL5 → PYTHON")
    print("="*60)
    
    # Verificar argumentos
    if len(sys.argv) < 2:
        print("\n❌ Error: Debes especificar el archivo MQL5")
        print("\nUso:")
        print("  python convert_strategy.py <ruta_al_archivo.mq5>")
        print("\nEjemplo:")
        print("  python convert_strategy.py '/home/pabloezm/.wine/drive_c/Program Files/MetaTrader 5/MQL5/Experts/MiEstrategia.mq5'")
        print("\nO para convertir DynoBreakSystem:")
        print("  python convert_strategy.py '/home/pabloezm/.wine/drive_c/Program Files/MetaTrader 5/MQL5/Experts/DynoBreakSystem.mq5'")
        sys.exit(1)
    
    mql5_path = sys.argv[1]
    
    # Verificar que el archivo existe
    if not Path(mql5_path).exists():
        print(f"\n❌ Error: Archivo no encontrado: {mql5_path}")
        sys.exit(1)
    
    # Convertir
    try:
        output_path = convert_mql5_strategy(mql5_path)
        
        print(f"\n✅ ¡Conversión exitosa!")
        print(f"\nAhora puedes probar la estrategia:")
        print(f"  python run_backtest.py")
        print(f"\nO importarla directamente:")
        print(f"  from strategies.{Path(output_path).stem} import *")
        
    except Exception as e:
        print(f"\n❌ Error durante la conversión: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
