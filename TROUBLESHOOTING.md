# 🔧 Solución de Problemas - Convertidor MQL5 → Python

## ⚠️ Problema: Estrategia Convertida con Errores de Sintaxis

### Síntoma
```
✗ Error en nbm_v030_strategy.py: unmatched ')' (nbm_v030_strategy.py, line 76)
```

### Causa
El convertidor automático tiene **limitaciones** al extraer lógica compleja de señales de MQL5.

### ✅ Solución

El convertidor ahora genera un **esqueleto limpio** que debes completar manualmente:

```python
def next(self):
    """Lógica de trading en cada barra"""
    # TODO: Implementar lógica de señales
    
    price = self.data.Close[-1]
    
    # Ejemplo:
    # if condicion_compra:
    #     if not self.position:
    #         self.buy()
    
    pass  # Reemplazar con tu lógica
```

---

## 🎯 Workflow Recomendado para Conversión

### 1. **Convertir Estructura Básica**

```bash
./venv/bin/python convert_strategy.py "MiEA.mq5"
```

Esto genera:
- ✅ Todos los parámetros `input`
- ✅ Indicadores (RSI, ATR, EMAs)
- ⚠️ Esqueleto de `next()` (sin lógica)

### 2. **Implementar Lógica de Señales Manualmente**

Abre el archivo MQL5 original y busca la lógica de entrada:

**MQL5:**
```mql5
// En tu EA original
if(Close[0] > iMA(...) && RSI < 30) {
    trade.Buy(...);
}
```

**Python (implementar en `next()`):**
```python
def next(self):
    price = self.data.Close[-1]
    
    # Condición de compra
    if price > self.ma[-1] and self.rsi[-1] < 30:
        if not self.position:
            self.buy()
```

### 3. **Probar la Estrategia**

```bash
./venv/bin/python select_strategy.py MiEstrategiaStrategy
```

---

## 📋 Checklist de Conversión Manual

Después de convertir, verifica:

- [ ] ✅ **Parámetros**: Todos los `input` están en la clase
- [ ] ✅ **Indicadores**: RSI, ATR, EMAs se calculan correctamente
- [ ] ⚠️ **Señales de entrada**: Implementar manualmente
- [ ] ⚠️ **Gestión de riesgo**: Implementar stop loss / take profit
- [ ] ⚠️ **Trailing stop**: Implementar si es necesario
- [ ] ⚠️ **Filtros de tiempo**: Implementar si es necesario

---

## 🔍 Ejemplo Completo de Conversión

### Estrategia MQL5 Original

```mql5
// SimpleBreakout.mq5
input int LookbackPeriod = 20;
input int ATRPeriod = 14;
input double ATRMultiplier = 1.5;

int atrHandle;
double highest, lowest;

int OnInit() {
    atrHandle = iATR(Symbol(), PERIOD_CURRENT, ATRPeriod);
    return INIT_SUCCEEDED;
}

void OnTick() {
    double atr[];
    CopyBuffer(atrHandle, 0, 0, 1, atr);
    
    highest = iHigh(Symbol(), PERIOD_CURRENT, iHighest(Symbol(), PERIOD_CURRENT, MODE_HIGH, LookbackPeriod, 0));
    lowest = iLow(Symbol(), PERIOD_CURRENT, iLowest(Symbol(), PERIOD_CURRENT, MODE_LOW, LookbackPeriod, 0));
    
    // Señal de compra: breakout alcista
    if(Close[0] > highest && atr[0] > ATRMultiplier * atr[1]) {
        trade.Buy(1, Symbol(), 0, Close[0] - atr[0] * 2, Close[0] + atr[0] * 3);
    }
    
    // Señal de venta: breakout bajista
    if(Close[0] < lowest && atr[0] > ATRMultiplier * atr[1]) {
        trade.Sell(1, Symbol(), 0, Close[0] + atr[0] * 2, Close[0] - atr[0] * 3);
    }
}
```

### Paso 1: Convertir Automáticamente

```bash
./venv/bin/python convert_strategy.py "SimpleBreakout.mq5"
```

### Paso 2: Código Generado (Esqueleto)

```python
class SimpleBreakoutStrategy(Strategy):
    LookbackPeriod = 20
    ATRPeriod = 14
    ATRMultiplier = 1.5
    
    def init(self):
        # ATR
        def calc_atr(high, low, close, period=14):
            h = pd.Series(high)
            l = pd.Series(low)
            c = pd.Series(close)
            tr1 = h - l
            tr2 = abs(h - c.shift())
            tr3 = abs(l - c.shift())
            tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
            return tr.rolling(window=period).mean()
        
        self.atr = self.I(calc_atr, self.data.High, self.data.Low, self.data.Close, self.ATRPeriod)
        
        # Rangos
        self.highest = self.I(lambda x: pd.Series(x).rolling(self.LookbackPeriod).max(), self.data.High)
        self.lowest = self.I(lambda x: pd.Series(x).rolling(self.LookbackPeriod).min(), self.data.Low)
    
    def next(self):
        # TODO: Implementar lógica
        pass
```

### Paso 3: Completar Lógica Manualmente

```python
def next(self):
    """Lógica de trading"""
    price = self.data.Close[-1]
    atr_current = self.atr[-1]
    atr_prev = self.atr[-2] if len(self.atr) > 1 else atr_current
    
    highest = self.highest[-1]
    lowest = self.lowest[-1]
    
    # Validar datos
    if np.isnan(atr_current) or np.isnan(highest) or np.isnan(lowest):
        return
    
    # Señal de compra: breakout alcista
    if price > highest and atr_current > self.ATRMultiplier * atr_prev:
        if not self.position:
            sl = price - atr_current * 2
            tp = price + atr_current * 3
            self.buy(sl=sl, tp=tp)
    
    # Señal de venta: breakout bajista
    elif price < lowest and atr_current > self.ATRMultiplier * atr_prev:
        if not self.position:
            sl = price + atr_current * 2
            tp = price - atr_current * 3
            self.sell(sl=sl, tp=tp)
```

### Paso 4: Probar

```bash
./venv/bin/python select_strategy.py SimpleBreakoutStrategy
```

---

## 🚨 Errores Comunes y Soluciones

### Error 1: "Estrategia no encontrada"

**Causa:** Nombre incorrecto o archivo con errores de sintaxis

**Solución:**
```bash
# Ver estrategias disponibles
./venv/bin/python select_strategy.py

# Usar el nombre exacto de la clase
./venv/bin/python select_strategy.py NBM_v030Strategy
```

### Error 2: "0 Trades ejecutados"

**Causa:** No implementaste la lógica de señales en `next()`

**Solución:** Completar el método `next()` con tu lógica de trading

### Error 3: "AttributeError: 'NBM_v030Strategy' object has no attribute 'ma_period'"

**Causa:** El convertidor usa nombres de parámetros que no existen

**Solución:** Reemplazar con los parámetros correctos de tu estrategia:
```python
# Antes (error)
self.ma = self.I(..., self.ma_period)

# Después (correcto)
self.ma = self.I(..., self.LookbackPeriod)
```

### Error 4: "unmatched ')'" o errores de sintaxis

**Causa:** Versión antigua del convertidor

**Solución:** El convertidor ha sido actualizado. Vuelve a convertir:
```bash
rm strategies/miestrategia_strategy.py
./venv/bin/python convert_strategy.py "MiEA.mq5"
```

---

## 💡 Tips para Conversión Exitosa

### 1. **Mantén la Lógica Simple**

Si tu EA de MQL5 es muy complejo, considera:
- Convertir solo la lógica core de señales
- Simplificar gestión de riesgo para el backtest
- Agregar complejidad después de validar lo básico

### 2. **Usa Comentarios del MQL5**

Copia los comentarios de tu EA original al código Python:

```python
def next(self):
    # Estrategia: Breakout con confirmación de ATR
    # Entrada: Precio rompe máximo de N barras
    # Confirmación: ATR > promedio
    # SL: 2x ATR
    # TP: 3x ATR
    
    # ... tu código ...
```

### 3. **Prueba Incremental**

No implementes todo de una vez:

```python
# Paso 1: Solo detectar señales (sin operar)
def next(self):
    if condicion_compra:
        print(f"Señal de compra en {self.data.index[-1]}")
    # No hacer self.buy() todavía

# Paso 2: Operar sin SL/TP
def next(self):
    if condicion_compra:
        if not self.position:
            self.buy()

# Paso 3: Agregar SL/TP
def next(self):
    if condicion_compra:
        if not self.position:
            self.buy(sl=..., tp=...)
```

### 4. **Compara con MT5**

Después de implementar:
1. Ejecuta backtest en Python
2. Ejecuta backtest en MT5 con los mismos datos
3. Compara número de trades y resultados
4. Ajusta diferencias

---

## 📚 Recursos

- **Documentación backtesting.py**: https://kernc.github.io/backtesting.py/
- **Ejemplos de estrategias**: Ver `strategies/dynobreak_strategy.py`
- **Guía del convertidor**: `CONVERTER_GUIDE.md`
- **Selección de estrategias**: `STRATEGY_SELECTION_GUIDE.md`

---

## ✅ Resumen

| Paso | Acción | Automático | Manual |
|------|--------|------------|--------|
| 1 | Convertir estructura | ✅ | - |
| 2 | Extraer parámetros | ✅ | - |
| 3 | Generar indicadores | ✅ | ⚠️ Revisar |
| 4 | Implementar señales | - | ✅ |
| 5 | Gestión de riesgo | - | ✅ |
| 6 | Probar y validar | ✅ | ✅ |

**El convertidor ahorra ~70% del trabajo**, pero la lógica de trading requiere implementación manual para garantizar precisión.

---

**¿Necesitas ayuda?** Revisa los ejemplos en `strategies/` o consulta la documentación.
