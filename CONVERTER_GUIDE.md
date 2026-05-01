# 🔄 Guía del Convertidor MQL5 → Python

## 📋 Descripción

El convertidor automático analiza tus estrategias MQL5 y genera código Python compatible con `backtesting.py`. Esto te permite probar tus EAs rápidamente sin reescribir todo el código manualmente.

## 🚀 Uso Básico

### Convertir una Estrategia

```bash
# Sintaxis básica
./venv/bin/python convert_strategy.py "<ruta_al_archivo.mq5>"

# Ejemplo con DynoBreakSystem
./venv/bin/python convert_strategy.py "/home/pabloezm/.wine/drive_c/Program Files/MetaTrader 5/MQL5/Experts/DynoBreakSystem.mq5"

# Ejemplo con otra estrategia
./venv/bin/python convert_strategy.py "/home/pabloezm/.wine/drive_c/Program Files/MetaTrader 5/MQL5/Experts/MiEstrategia.mq5"
```

### Desde Python

```python
from utils.mql5_to_python_converter import convert_mql5_strategy

# Convertir estrategia
output_path = convert_mql5_strategy(
    mql5_path="/ruta/a/estrategia.mq5",
    output_dir="strategies"
)

print(f"Estrategia generada en: {output_path}")
```

## 🎯 Qué Convierte Automáticamente

### ✅ Soportado

| Elemento MQL5 | Conversión Python | Estado |
|---------------|-------------------|--------|
| **Inputs** | Parámetros de clase | ✅ Completo |
| **Indicadores EMA/SMA** | `iMA()` → pandas EMA | ✅ Completo |
| **RSI** | `iRSI()` → cálculo manual | ✅ Completo |
| **ATR** | `iATR()` → cálculo manual | ✅ Completo |
| **MACD** | `iMACD()` → pandas | ✅ Completo |
| **Bollinger Bands** | `iBands()` → pandas | ✅ Completo |
| **Stochastic** | `iStochastic()` → pandas | ✅ Completo |
| **Variables globales** | Variables de clase | ✅ Completo |
| **Tipos de datos** | int, float, bool, str | ✅ Completo |

### ⚠️ Requiere Revisión Manual

| Elemento | Razón |
|----------|-------|
| **Lógica de señales compleja** | Puede necesitar ajustes |
| **OrderSend/OrderModify** | Convertir a `buy()`/`sell()` |
| **Gestión de posiciones** | Adaptar a backtesting.py |
| **Trailing stops** | Implementar en `next()` |
| **Funciones personalizadas** | Traducir manualmente |

## 📝 Proceso de Conversión

### 1. Análisis del Código MQL5

El convertidor extrae:
- ✅ Parámetros `input`
- ✅ Indicadores técnicos
- ✅ Condiciones de compra/venta
- ✅ Variables globales

### 2. Generación de Código Python

Crea una clase que hereda de `Strategy`:

```python
class MiEstrategiaStrategy(Strategy):
    # Parámetros (de inputs MQL5)
    periodo = 20
    stop_loss = 50
    
    def init(self):
        # Indicadores
        self.sma = self.I(...)
    
    def next(self):
        # Lógica de trading
        if condicion:
            self.buy()
```

### 3. Revisión y Ajustes

Después de la conversión:
1. ✅ Revisar lógica de señales
2. ✅ Ajustar nombres de variables
3. ✅ Implementar gestión de riesgo
4. ✅ Probar con backtest

## 🔧 Ejemplo Completo

### Estrategia MQL5 Original

```mql5
// MiEstrategia.mq5
input int Periodo = 20;
input double StopLoss = 50;

int smaHandle;

int OnInit() {
    smaHandle = iMA(Symbol(), PERIOD_CURRENT, Periodo, 0, MODE_SMA, PRICE_CLOSE);
    return INIT_SUCCEEDED;
}

void OnTick() {
    double sma[];
    CopyBuffer(smaHandle, 0, 0, 1, sma);
    
    if(Close[0] > sma[0]) {
        // Comprar
        trade.Buy(1, Symbol(), 0, Close[0] - StopLoss, 0);
    }
}
```

### Código Python Generado

```python
class MiEstrategiaStrategy(Strategy):
    Periodo = 20
    StopLoss = 50
    
    def init(self):
        self.sma = self.I(lambda x: pd.Series(x).rolling(self.Periodo).mean(), 
                         self.data.Close)
    
    def next(self):
        price = self.data.Close[-1]
        
        if price > self.sma[-1]:
            if not self.position:
                sl = price - self.StopLoss
                self.buy(sl=sl)
```

## 🎓 Mejores Prácticas

### 1. Estructura Clara en MQL5

Para mejor conversión, organiza tu código MQL5:

```mql5
// ✅ BUENO: Inputs agrupados
input group "=== RISK ==="
input double RiskPercent = 1.0;
input double MaxLoss = 100;

// ✅ BUENO: Señales claras
if(condicion1 && condicion2) {
    trade.Buy(...);
}

// ❌ EVITAR: Lógica muy compleja en una línea
if((a&&b)||(c&&d&&(e||f))) { ... }
```

### 2. Nombres Descriptivos

```mql5
// ✅ BUENO
input int FastEMA = 9;
input int SlowEMA = 21;

// ❌ EVITAR
input int p1 = 9;
input int p2 = 21;
```

### 3. Comentarios

```mql5
// ✅ BUENO: Comentarios útiles
// Señal de compra: EMA rápida cruza por encima de EMA lenta
if(fastEMA[0] > slowEMA[0] && fastEMA[1] <= slowEMA[1]) {
    trade.Buy(...);
}
```

## 🔍 Verificación Post-Conversión

### Checklist

- [ ] ✅ Todos los parámetros convertidos
- [ ] ✅ Indicadores funcionando
- [ ] ✅ Señales de compra/venta correctas
- [ ] ✅ Gestión de riesgo implementada
- [ ] ✅ Backtest ejecuta sin errores
- [ ] ✅ Resultados coherentes

### Probar la Estrategia Convertida

```python
from strategies.miestrategia_strategy import MiEstrategiaStrategy
from run_backtest import run_backtest

# Probar con datos automáticos
stats, bt = run_backtest(
    symbol='MNQ',
    interval='5m',
    initial_cash=10000
)
```

## 🐛 Solución de Problemas

### Error: "Indicador no encontrado"

**Problema:** El convertidor no reconoce un indicador personalizado

**Solución:** Implementarlo manualmente en `init()`:

```python
def init(self):
    # Indicador personalizado
    def mi_indicador(data):
        # Tu lógica aquí
        return resultado
    
    self.mi_ind = self.I(mi_indicador, self.data.Close)
```

### Error: "Señales no generadas"

**Problema:** La lógica de señales no se convirtió correctamente

**Solución:** Revisar y ajustar en `next()`:

```python
def next(self):
    # Debug
    print(f"Price: {self.data.Close[-1]}, SMA: {self.sma[-1]}")
    
    # Implementar lógica manualmente
    if self.data.Close[-1] > self.sma[-1]:
        if not self.position:
            self.buy()
```

## 📚 Recursos Adicionales

- [Documentación backtesting.py](https://kernc.github.io/backtesting.py/)
- [Guía de indicadores pandas](https://pandas.pydata.org/docs/)
- [MQL5 Reference](https://www.mql5.com/en/docs)

## 💡 Tips Avanzados

### Convertir Múltiples Estrategias

```bash
# Script para convertir todas las estrategias
for file in "/home/pabloezm/.wine/drive_c/Program Files/MetaTrader 5/MQL5/Experts"/*.mq5; do
    ./venv/bin/python convert_strategy.py "$file"
done
```

### Comparar Resultados MQL5 vs Python

1. Ejecutar backtest en MT5
2. Ejecutar backtest en Python
3. Comparar métricas clave
4. Ajustar si hay diferencias

### Optimización Post-Conversión

```python
from run_backtest import optimize_strategy

# Optimizar parámetros automáticamente
stats = optimize_strategy(
    symbol='MNQ',
    interval='5m'
)
```

---

## 🎯 Resumen

El convertidor te ahorra **80-90% del trabajo** de traducción manual. Los pasos típicos son:

1. ✅ Ejecutar convertidor (1 minuto)
2. ✅ Revisar código generado (5-10 minutos)
3. ✅ Ajustar señales si necesario (5-15 minutos)
4. ✅ Probar backtest (1 minuto)
5. ✅ Optimizar parámetros (5-30 minutos)

**Total: 15-60 minutos** vs 2-4 horas de conversión manual completa.

---

**¿Preguntas?** Revisa los ejemplos en `strategies/` o consulta la documentación.
