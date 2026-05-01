# 🚀 Futures Backtesting System

Sistema completo de backtesting para estrategias de trading en futuros de índices (MNQ, MES, NQ, ES) usando `backtesting.py`.

## ⚡ NUEVO: Convertidor Automático MQL5 → Python

Convierte tus estrategias de MetaTrader 5 a Python automáticamente para probarlas rápidamente:

```bash
./venv/bin/python convert_strategy.py "<ruta_a_tu_EA.mq5>"
```

Ver [CONVERTER_GUIDE.md](CONVERTER_GUIDE.md) para más detalles.

## 📁 Estructura del Proyecto

```
futures-backtesting/
├── strategies/          # Estrategias de trading
│   ├── dynobreak_strategy.py   # DynoBreak System v3.0
│   └── __init__.py
├── utils/              # Utilidades
│   ├── futures_config.py       # Configuración de contratos
│   ├── data_loader.py          # Descarga de datos
│   └── __init__.py
├── data/               # Datos históricos (CSV)
├── results/            # Resultados de backtests
├── run_backtest.py     # Script principal
└── requirements.txt    # Dependencias
```

## 🔧 Instalación

```bash
cd /home/pabloezm/CascadeProjects/futures-backtesting

# Crear entorno virtual (recomendado)
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

## 📊 Contratos Soportados

| Símbolo | Nombre | Point Value | Comisión | Margen |
|---------|--------|-------------|----------|--------|
| **MNQ** | Micro E-mini Nasdaq-100 | $2/punto | $0.50 | ~$1,500 |
| **MES** | Micro E-mini S&P 500 | $5/punto | $0.50 | ~$1,200 |
| **NQ** | E-mini Nasdaq-100 | $20/punto | $2.50 | ~$15,000 |
| **ES** | E-mini S&P 500 | $50/punto | $2.50 | ~$12,000 |

## 🎯 Uso Básico

### 1. Ejecutar Backtest Simple

```python
python run_backtest.py
```

Esto ejecutará un backtest de **DynoBreak Strategy** en **MNQ** con datos de los últimos 2 meses.

### 2. Backtest Personalizado

```python
from run_backtest import run_backtest

stats, bt = run_backtest(
    symbol='MNQ',           # MNQ, MES, NQ, ES
    start_date='2024-01-01',
    end_date='2024-11-01',
    interval='5m',          # 1m, 5m, 15m, 30m, 1h
    initial_cash=10000,
    use_saved_data=False
)
```

### 3. Optimización de Parámetros

```python
from run_backtest import optimize_strategy

stats = optimize_strategy(
    symbol='MNQ',
    start_date='2024-09-01',
    end_date='2024-11-01',
    interval='5m'
)
```

## 📈 DynoBreak Strategy

### Características

- **4 Estrategias Combinadas**:
  - ✅ Cruces de EMA (9/21)
  - ✅ Breakouts de rango
  - ✅ Momentum puro
  - ✅ Pullbacks a EMA

- **Risk Management**:
  - Stop Loss dinámico basado en ATR
  - Risk/Reward: 1.5:1 a 3.0:1
  - Límite de pérdida diaria: $300
  - Target diario: $450
  - Máximo 8 trades por día

- **Filtros Opcionales**:
  - Filtro de tendencia (EMA 50)
  - Filtro RSI
  - Horario de trading

### Parámetros Ajustables

```python
# EMAs
fast_ema = 9
slow_ema = 21
trend_ema = 50

# Risk Management
base_risk_pct = 1.2
max_stop_loss_usd = 18.0
min_risk_reward = 1.5
atr_multiplier = 1.8

# Estrategias activas
use_ema_cross = True
use_breakout = True
use_momentum = True
use_pullback = True

# Filtros
use_trend_filter = False
use_rsi_filter = False
```

## 📥 Descarga de Datos

### Descargar Datos Históricos

```python
from utils.data_loader import download_futures_data

# Descargar MNQ 5 minutos
data = download_futures_data(
    symbol='NQ=F',
    start_date='2024-01-01',
    end_date='2024-11-01',
    interval='5m',
    save_csv=True
)
```

### Intervalos Disponibles

- `1m` - 1 minuto (máx 7 días)
- `5m` - 5 minutos (máx 60 días)
- `15m` - 15 minutos (máx 60 días)
- `30m` - 30 minutos
- `1h` - 1 hora
- `1d` - 1 día

**Nota**: Yahoo Finance tiene límites en datos intraday. Para períodos largos, descarga por bloques.

## 📊 Análisis de Resultados

Los resultados se guardan automáticamente en `results/`:

- **HTML**: Gráfico interactivo con trades
- **TXT**: Estadísticas completas

### Métricas Principales

- **Return %**: Retorno total
- **Sharpe Ratio**: Retorno ajustado por riesgo
- **Max Drawdown**: Máxima caída
- **Win Rate**: % de trades ganadores
- **Profit Factor**: Ganancias/Pérdidas
- **# Trades**: Total de operaciones

## 🔄 Crear Nueva Estrategia

```python
from backtesting import Strategy
import pandas_ta as ta

class MiEstrategia(Strategy):
    # Parámetros
    periodo = 20
    
    def init(self):
        # Inicializar indicadores
        close = self.data.Close
        self.sma = self.I(ta.sma, close, self.periodo)
    
    def next(self):
        # Lógica de trading
        if self.data.Close[-1] > self.sma[-1]:
            if not self.position:
                self.buy()
        elif self.data.Close[-1] < self.sma[-1]:
            if self.position:
                self.position.close()
```

Luego úsala en `run_backtest.py`:

```python
from strategies.mi_estrategia import MiEstrategia

bt = Backtest(data, MiEstrategia, cash=10000)
stats = bt.run()
```

## 🎓 Ejemplos de Uso

### Ejemplo 1: Comparar Timeframes

```python
for interval in ['1m', '5m', '15m', '30m']:
    stats, _ = run_backtest(
        symbol='MNQ',
        interval=interval,
        start_date='2024-10-01',
        end_date='2024-11-01'
    )
    print(f"{interval}: Return={stats['Return [%]']:.2f}%")
```

### Ejemplo 2: Comparar Símbolos

```python
for symbol in ['MNQ', 'MES']:
    stats, _ = run_backtest(
        symbol=symbol,
        interval='5m',
        start_date='2024-10-01',
        end_date='2024-11-01'
    )
    print(f"{symbol}: Sharpe={stats['Sharpe Ratio']:.2f}")
```

### Ejemplo 3: Walk-Forward Testing

```python
# Entrenar en período 1
train_stats = run_backtest(
    symbol='MNQ',
    start_date='2024-01-01',
    end_date='2024-06-30',
    interval='5m'
)

# Validar en período 2
test_stats = run_backtest(
    symbol='MNQ',
    start_date='2024-07-01',
    end_date='2024-11-01',
    interval='5m'
)
```

## ⚠️ Consideraciones Importantes

1. **Datos Históricos**: Yahoo Finance puede tener gaps en datos intraday
2. **Comisiones**: Ajusta según tu broker
3. **Slippage**: No está incluido por defecto
4. **Horarios**: Los datos están en UTC, ajusta según tu zona horaria
5. **Overfitting**: No sobre-optimices en un solo período

## 🔗 Recursos

- [Documentación backtesting.py](https://kernc.github.io/backtesting.py/)
- [pandas-ta Indicators](https://github.com/twopirllc/pandas-ta)
- [CME Group - Especificaciones](https://www.cmegroup.com/markets/equities/nasdaq/micro-e-mini-nasdaq-100.html)

## 📝 Próximos Pasos

1. ✅ Instalar dependencias
2. ✅ Ejecutar primer backtest
3. ⏳ Descargar datos históricos extensos
4. ⏳ Optimizar parámetros
5. ⏳ Validar en diferentes períodos
6. ⏳ Implementar en MT5

## 🤝 Contribuir

Para agregar nuevas estrategias:
1. Crear archivo en `strategies/`
2. Heredar de `Strategy`
3. Implementar `init()` y `next()`
4. Probar con `run_backtest.py`

---

**Autor**: Pablo Ez. Moscardo  
**Versión**: 1.1  
**Fecha**: Mayo 2026
