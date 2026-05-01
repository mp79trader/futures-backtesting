# 🚀 Guía de Inicio Rápido

## Paso 1: Instalación (5 minutos)

```bash
# Navegar al proyecto
cd /home/pabloezm/CascadeProjects/futures-backtesting

# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

## Paso 2: Primera Prueba (2 minutos)

```bash
# Ejecutar test rápido
python quick_test.py
```

Esto descargará datos de MNQ de los últimos 7 días y ejecutará un backtest.

## Paso 3: Ver Resultados

Los resultados se guardan en `results/`:
- **HTML**: Gráfico interactivo (abre en navegador)
- **TXT**: Estadísticas detalladas

## Paso 4: Personalizar

### Cambiar Símbolo

```python
# En run_backtest.py, línea ~150
stats, bt = run_backtest(
    symbol='MES',  # Cambiar a MES, NQ, o ES
    ...
)
```

### Cambiar Timeframe

```python
stats, bt = run_backtest(
    symbol='MNQ',
    interval='15m',  # Cambiar a 1m, 5m, 15m, 30m, 1h
    ...
)
```

### Cambiar Fechas

```python
stats, bt = run_backtest(
    symbol='MNQ',
    start_date='2024-01-01',  # Fecha inicio
    end_date='2024-06-30',    # Fecha fin
    ...
)
```

## Paso 5: Optimizar Parámetros

```python
# En run_backtest.py, descomentar líneas ~160-165
optimize_stats = optimize_strategy(
    symbol='MNQ',
    start_date='2024-09-01',
    end_date='2024-11-01',
    interval='5m'
)
```

Esto probará diferentes combinaciones de parámetros y encontrará la mejor.

## Paso 6: Crear Tu Estrategia

1. Copia `strategies/dynobreak_strategy.py`
2. Renombra a `strategies/mi_estrategia.py`
3. Modifica la lógica en `next()`
4. Importa en `run_backtest.py`

## 📊 Interpretando Resultados

### Métricas Clave

- **Return %**: > 20% anual es excelente
- **Sharpe Ratio**: > 1.5 es bueno, > 2.0 es excelente
- **Max Drawdown**: < 20% es aceptable
- **Win Rate**: 50-60% es típico para estrategias de momentum
- **Profit Factor**: > 1.5 es rentable, > 2.0 es excelente

### Ejemplo de Buenos Resultados

```
Return: 45.2%
Sharpe Ratio: 2.1
Max Drawdown: 12.3%
Win Rate: 58%
Profit Factor: 2.4
Total Trades: 156
```

## ⚠️ Consejos Importantes

1. **No sobre-optimices**: Si optimizas en un período, valida en otro diferente
2. **Walk-forward**: Entrena en 70% de datos, valida en 30%
3. **Comisiones**: Incluye comisiones realistas ($0.50 para micros)
4. **Slippage**: En mercados rápidos, agrega 1-2 ticks de slippage
5. **Horarios**: Filtra por horarios de mayor liquidez (9:30-15:00 ET)

## 🎯 Workflow Recomendado

```
1. Backtest en período largo (6+ meses)
   ↓
2. Optimizar parámetros
   ↓
3. Validar en período diferente
   ↓
4. Probar en múltiples timeframes
   ↓
5. Forward test en demo MT5
   ↓
6. Live trading con capital pequeño
```

## 🔧 Troubleshooting

### Error: "No se pudieron descargar datos"

- Yahoo Finance tiene límites en datos intraday
- Para 1m: máximo 7 días
- Para 5m: máximo 60 días
- Solución: Descarga por bloques más pequeños

### Error: "Module not found"

```bash
# Asegúrate de estar en el entorno virtual
source venv/bin/activate

# Reinstala dependencias
pip install -r requirements.txt
```

### Gráficos no se abren

Los gráficos se guardan en `results/`. Ábrelos manualmente con tu navegador.

## 📚 Próximos Pasos

1. Lee el `README.md` completo
2. Experimenta con diferentes parámetros
3. Crea tus propias estrategias
4. Compara MNQ vs MES
5. Prueba diferentes horarios de trading

## 🆘 Ayuda

Si tienes problemas:
1. Revisa que todas las dependencias estén instaladas
2. Verifica que estés en el entorno virtual
3. Comprueba que las fechas sean válidas
4. Revisa los logs de error

---

**¡Listo para empezar!** 🎉

Ejecuta `python quick_test.py` y comienza a probar estrategias.
