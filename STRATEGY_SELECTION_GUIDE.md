# 🎯 Guía de Selección de Estrategias

## 📋 Ver Estrategias Disponibles

```bash
./venv/bin/python select_strategy.py
```

Esto muestra todas las estrategias en la carpeta `strategies/`.

---

## 🚀 Formas de Ejecutar Estrategias

### **Opción 1: Ejecutar Estrategia Específica (Recomendado)**

```bash
# Sintaxis
./venv/bin/python select_strategy.py <NOMBRE_ESTRATEGIA> [SYMBOL] [INTERVAL]

# Ejemplos
./venv/bin/python select_strategy.py DynoBreakStrategy
./venv/bin/python select_strategy.py DynoBreakStrategy MES 15m
./venv/bin/python select_strategy.py MiEstrategiaStrategy MNQ 5m
```

### **Opción 2: Ejecutar Todas las Estrategias (Comparación)**

```bash
# Ejecuta TODAS las estrategias y las compara
./venv/bin/python run_all_strategies.py

# Con parámetros personalizados
./venv/bin/python run_all_strategies.py MES 15m
```

Esto genera un ranking automático:
- 🥇 Mejor Sharpe Ratio
- 💰 Mejor Retorno
- 🎯 Mejor Win Rate

### **Opción 3: Desde Python (Programático)**

```python
from run_backtest import run_backtest

# Ejecutar estrategia específica
stats, bt = run_backtest(
    symbol='MNQ',
    interval='5m',
    strategy_name='DynoBreakStrategy'  # ← Cambiar aquí
)

# Ejecutar otra estrategia
stats, bt = run_backtest(
    symbol='MES',
    interval='15m',
    strategy_name='MiEstrategiaStrategy'
)
```

### **Opción 4: Modificar run_backtest.py (Por Defecto)**

Edita la línea 237 en `run_backtest.py`:

```python
stats, bt = run_backtest(
    symbol='MNQ',
    interval='5m',
    strategy_name='DynoBreakStrategy'  # ← Cambiar aquí
)
```

Luego ejecuta:
```bash
./venv/bin/python run_backtest.py
```

---

## 📊 Ejemplos de Uso

### Ejemplo 1: Probar DynoBreak en MNQ 5m

```bash
./venv/bin/python select_strategy.py DynoBreakStrategy MNQ 5m
```

### Ejemplo 2: Probar en MES 15m

```bash
./venv/bin/python select_strategy.py DynoBreakStrategy MES 15m
```

### Ejemplo 3: Comparar Todas las Estrategias

```bash
./venv/bin/python run_all_strategies.py MNQ 5m
```

Salida:
```
🏆 RANKING DE ESTRATEGIAS
============================================================

📊 Por Sharpe Ratio:
------------------------------------------------------------
🥇 DynoBreakStrategy
   Return:   16.38% | Sharpe:  1.36 | DD:  -9.95% | Win:  42.3% | Trades: 400
🥈 MiEstrategia2
   Return:   12.50% | Sharpe:  1.15 | DD:  -7.20% | Win:  55.0% | Trades: 250
```

---

## 🔍 Listar Estrategias Disponibles

### Desde Terminal

```bash
./venv/bin/python select_strategy.py
```

### Desde Python

```python
from run_backtest import list_strategies

list_strategies()
```

Salida:
```
📋 Estrategias disponibles:

  ✓ DynoBreakStrategy
    Archivo: dynobreak_strategy.py
  ✓ MiEstrategiaStrategy
    Archivo: miestrategia_strategy.py
```

---

## 📁 Estructura de Estrategias

Tus estrategias deben estar en `strategies/` con este formato:

```
strategies/
├── dynobreak_strategy.py       # DynoBreakStrategy
├── miestrategia_strategy.py    # MiEstrategiaStrategy
└── otra_strategy.py            # OtraStrategy
```

Cada archivo debe contener una clase que termine en `Strategy`:

```python
# miestrategia_strategy.py
from backtesting import Strategy

class MiEstrategiaStrategy(Strategy):
    # Parámetros
    periodo = 20
    
    def init(self):
        # Indicadores
        pass
    
    def next(self):
        # Lógica de trading
        pass
```

---

## 🎓 Workflow Recomendado

### 1. **Desarrollo de Nueva Estrategia**

```bash
# Convertir desde MQL5
./venv/bin/python convert_strategy.py "MiEA.mq5"

# O crear manualmente en strategies/
```

### 2. **Prueba Rápida**

```bash
# Probar la nueva estrategia
./venv/bin/python select_strategy.py MiEstrategiaStrategy
```

### 3. **Comparación**

```bash
# Comparar con otras estrategias
./venv/bin/python run_all_strategies.py
```

### 4. **Optimización**

```python
from run_backtest import optimize_strategy

stats = optimize_strategy(
    symbol='MNQ',
    interval='5m',
    strategy_name='MiEstrategiaStrategy'
)
```

### 5. **Validación en MT5**

Implementar la estrategia ganadora en MQL5 y validar.

---

## 🔧 Configuración Avanzada

### Ejecutar con Parámetros Personalizados

```python
from run_backtest import run_backtest

stats, bt = run_backtest(
    symbol='MNQ',
    start_date='2024-10-01',
    end_date='2024-11-01',
    interval='15m',
    initial_cash=20000,
    strategy_name='DynoBreakStrategy'
)
```

### Comparar Múltiples Símbolos

```bash
# MNQ
./venv/bin/python select_strategy.py DynoBreakStrategy MNQ 5m

# MES
./venv/bin/python select_strategy.py DynoBreakStrategy MES 5m

# NQ (full size)
./venv/bin/python select_strategy.py DynoBreakStrategy NQ 5m
```

---

## ⚡ Atajos Rápidos

```bash
# Ver estrategias
./venv/bin/python select_strategy.py

# Ejecutar DynoBreak (por defecto)
./venv/bin/python run_backtest.py

# Comparar todas
./venv/bin/python run_all_strategies.py

# Ejecutar específica
./venv/bin/python select_strategy.py <NOMBRE>
```

---

## 📝 Resumen

| Acción | Comando |
|--------|---------|
| **Ver estrategias** | `./venv/bin/python select_strategy.py` |
| **Ejecutar una** | `./venv/bin/python select_strategy.py DynoBreakStrategy` |
| **Ejecutar todas** | `./venv/bin/python run_all_strategies.py` |
| **Ejecutar por defecto** | `./venv/bin/python run_backtest.py` |
| **Convertir MQL5** | `./venv/bin/python convert_strategy.py "EA.mq5"` |

---

**¡Ahora puedes gestionar múltiples estrategias fácilmente!** 🚀
