"""
EA Ultimate AI v4.0 - Convertido de MQL5 a Python
Sistema de IA con Deep Learning y Reconocimiento Total
Pablo Ez. Moscardo - Punto & Coma trading
"""
from backtesting import Strategy
import pandas as pd
import numpy as np
from dataclasses import dataclass
from typing import List, Tuple
import warnings
warnings.filterwarnings('ignore')


@dataclass
class Gene:
    """Estructura para algoritmo genético"""
    lookback_period: int
    min_range: float
    stop_loss_multiplier: float
    take_profit_multiplier1: float
    take_profit_multiplier2: float
    partial_close_percent: float
    atr_period: int
    atr_multiplier: float
    ma_period: int
    volume_multiplier: float
    aggressiveness: float
    max_trades_per_day: int
    dynamic_stop_multiplier: float
    time_based_stop_minutes: int
    fitness: float = 0.0
    trades_count: int = 0
    win_rate: float = 0.0
    profit_factor: float = 1.0


@dataclass
class TradeMemory:
    """Memoria de operaciones para aprendizaje"""
    timestamp: pd.Timestamp
    entry_price: float
    exit_price: float
    profit: float
    direction: int  # 1=Long, -1=Short
    market_features: np.ndarray
    was_winner: bool
    atr_at_entry: float
    hour_of_day: int
    day_of_week: int


class NeuralNetwork:
    """Red Neuronal de 4 capas con Dropout"""
    def __init__(self, input_size=25, h1=40, h2=30, h3=20, output=3, lr=0.01):
        # Inicialización Xavier/He
        self.weights_input = np.random.randn(input_size, h1) * np.sqrt(2.0 / input_size)
        self.weights_hidden1 = np.random.randn(h1, h2) * np.sqrt(2.0 / h1)
        self.weights_hidden2 = np.random.randn(h2, h3) * np.sqrt(2.0 / h2)
        self.weights_hidden3 = np.random.randn(h3, output) * np.sqrt(2.0 / h3)
        
        self.bias_hidden1 = np.zeros(h1)
        self.bias_hidden2 = np.zeros(h2)
        self.bias_hidden3 = np.zeros(h3)
        self.bias_output = np.zeros(output)
        
        self.lr = lr
        
        # Cache para backpropagation
        self.cache = {}
    
    def leaky_relu(self, x, alpha=0.01):
        return np.where(x > 0, x, alpha * x)
    
    def leaky_relu_derivative(self, x, alpha=0.01):
        return np.where(x > 0, 1, alpha)
    
    def softmax(self, x):
        exp_x = np.exp(x - np.max(x))
        return exp_x / np.sum(exp_x)
    
    def forward(self, inputs):
        """Forward pass con 4 capas"""
        # Layer 1
        z1 = np.dot(inputs, self.weights_input) + self.bias_hidden1
        a1 = self.leaky_relu(z1)
        
        # Layer 2
        z2 = np.dot(a1, self.weights_hidden1) + self.bias_hidden2
        a2 = self.leaky_relu(z2)
        
        # Layer 3
        z3 = np.dot(a2, self.weights_hidden2) + self.bias_hidden3
        a3 = self.leaky_relu(z3)
        
        # Output
        z4 = np.dot(a3, self.weights_hidden3) + self.bias_output
        output = self.softmax(z4)
        
        # Guardar para backprop
        self.cache = {
            'inputs': inputs, 'z1': z1, 'a1': a1,
            'z2': z2, 'a2': a2, 'z3': z3, 'a3': a3,
            'z4': z4, 'output': output
        }
        
        return output
    
    def backward(self, target):
        """Backpropagation para actualizar pesos"""
        # Gradiente de salida
        output_grad = target - self.cache['output']
        
        # Actualizar pesos Hidden3 -> Output
        self.weights_hidden3 += self.lr * np.outer(self.cache['a3'], output_grad)
        self.bias_output += self.lr * output_grad
        
        # Backprop a Hidden3
        hidden3_grad = np.dot(output_grad, self.weights_hidden3.T) * self.leaky_relu_derivative(self.cache['z3'])
        self.weights_hidden2 += self.lr * np.outer(self.cache['a2'], hidden3_grad)
        self.bias_hidden3 += self.lr * hidden3_grad
        
        # Backprop a Hidden2
        hidden2_grad = np.dot(hidden3_grad, self.weights_hidden2.T) * self.leaky_relu_derivative(self.cache['z2'])
        self.weights_hidden1 += self.lr * np.outer(self.cache['a1'], hidden2_grad)
        self.bias_hidden2 += self.lr * hidden2_grad
        
        # Backprop a Hidden1
        hidden1_grad = np.dot(hidden2_grad, self.weights_hidden1.T) * self.leaky_relu_derivative(self.cache['z1'])
        self.weights_input += self.lr * np.outer(self.cache['inputs'], hidden1_grad)
        self.bias_hidden1 += self.lr * hidden1_grad


class EA_UltimateAI_Strategy(Strategy):
    """Sistema Ultimate AI v4.0"""
    
    # === CONFIGURACIÓN BÁSICA ===
    RiskPercentage = 1.0
    MaxDailyLoss = 3.0
    
    # === MACHINE LEARNING ===
    EnableLearning = True
    LearningMemory = 150
    MutationRate = 0.15
    GenerationSize = 25
    ElitismRate = 0.2
    
    # === NEURAL NETWORK ===
    InputNeurons = 25
    HiddenLayer1 = 40
    HiddenLayer2 = 30
    HiddenLayer3 = 20
    OutputNeurons = 3
    LearningRateNN = 0.01
    
    # === PATTERN RECOGNITION ===
    UseCandlePatterns = True
    UseVolumeProfile = True
    UseMarketStructure = True
    
    # === DYNAMIC STOP LOSS ===
    UseDynamicStop = True
    VolatilityMultiplier = 1.5
    UseStructureStop = True
    
    # === FILTROS ===
    UseATRFilter = False  # Desactivado por defecto para más entradas
    UseTradesPerDayLimit = False
    ConfidenceThreshold = 0.45  # Reducido significativamente para permitir entradas
    
    # === LOGGING ===
    VerboseLogging = True  # Activar para ver todas las evaluaciones
    
    def init(self):
        """Inicializar sistema de IA"""
        print("\n🚀 === INICIANDO SISTEMA ULTIMATE AI v4.0 ===")
        
        # Calcular indicadores técnicos
        self._calculate_indicators()
        
        # Inicializar Red Neuronal con sesgo hacia trading
        self.neural_net = NeuralNetwork(
            input_size=self.InputNeurons,
            h1=self.HiddenLayer1,
            h2=self.HiddenLayer2,
            h3=self.HiddenLayer3,
            output=self.OutputNeurons,
            lr=self.LearningRateNN
        )
        
        # Pre-entrenar la red con sesgo hacia acciones (menos HOLD)
        self._pretrain_neural_network()
        
        # Inicializar población de genes
        self.gene_population = self._initialize_population()
        self.current_gene = self._select_best_gene()
        self.current_generation = 0
        
        # Memoria de trades
        self.trade_history: List[TradeMemory] = []
        
        # Control de estado
        self.daily_trades = 0
        self.daily_pnl = 0
        self.start_day_balance = self.equity
        self.last_day = None
        self.entry_price = 0
        self.stop_loss = 0  # Guardar SL manualmente
        self.tp1_price = 0
        self.tp2_price = 0
        self.entry_time = None
        self.tp1_hit = False
        
        # Estadísticas
        self.total_wins = 0
        self.total_losses = 0
        self.last_learning_time = 0
        
        print(f"✅ Sistema iniciado - Gen: {self.current_generation} | Fitness: {self.current_gene.fitness:.2f}")
        print(f"📊 Umbral de confianza: {self.ConfidenceThreshold*100}%")
        print(f"⚙️  Filtros: ATR={self.UseATRFilter}, TradesLimit={self.UseTradesPerDayLimit}")
    
    def _pretrain_neural_network(self):
        """Pre-entrenar la red para que sea más agresiva (menos HOLD)"""
        print("🧠 Pre-entrenando red neuronal...")
        
        # Crear datos sintéticos que favorezcan BUY/SELL sobre HOLD
        for _ in range(50):
            # Features aleatorios
            features = np.random.random(25) * 0.5 + 0.25
            
            # Target que favorece trading
            target = np.array([0.4, 0.4, 0.2])  # Menos HOLD
            
            # Entrenar
            self.neural_net.forward(features)
            self.neural_net.backward(target)
        
        print("   ✅ Pre-entrenamiento completado")
    
    def _calculate_indicators(self):
        """Calcular todos los indicadores necesarios"""
        close = self.data.Close
        high = self.data.High
        low = self.data.Low
        
        # RSI
        def calc_rsi(prices, period=14):
            delta = pd.Series(prices).diff()
            gain = delta.where(delta > 0, 0).rolling(period).mean()
            loss = -delta.where(delta < 0, 0).rolling(period).mean()
            rs = gain / (loss + 1e-10)
            return 100 - (100 / (1 + rs))
        
        self.rsi = self.I(calc_rsi, close, 14)
        
        # ATR
        def calc_atr(high, low, close, period=14):
            h, l, c = pd.Series(high), pd.Series(low), pd.Series(close)
            tr1 = h - l
            tr2 = abs(h - c.shift())
            tr3 = abs(l - c.shift())
            tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
            return tr.rolling(period).mean()
        
        self.atr = self.I(calc_atr, high, low, close, 14)
        
        # Moving Averages
        self.ema50 = self.I(lambda x: pd.Series(x).ewm(span=50).mean(), close)
        self.ema200 = self.I(lambda x: pd.Series(x).ewm(span=200).mean(), close)
        
        # MACD
        def calc_macd(close):
            ema12 = pd.Series(close).ewm(span=12).mean()
            ema26 = pd.Series(close).ewm(span=26).mean()
            return ema12 - ema26
        
        self.macd = self.I(calc_macd, close)
        
        # Bollinger Bands
        def calc_bb_upper(close, period=20, std=2):
            sma = pd.Series(close).rolling(period).mean()
            rolling_std = pd.Series(close).rolling(period).std()
            return sma + (rolling_std * std)
        
        def calc_bb_lower(close, period=20, std=2):
            sma = pd.Series(close).rolling(period).mean()
            rolling_std = pd.Series(close).rolling(period).std()
            return sma - (rolling_std * std)
        
        self.bb_upper = self.I(calc_bb_upper, close)
        self.bb_lower = self.I(calc_bb_lower, close)
        
        # ADX
        def calc_adx(high, low, close, period=14):
            h, l, c = pd.Series(high), pd.Series(low), pd.Series(close)
            plus_dm = h.diff()
            minus_dm = -l.diff()
            plus_dm[plus_dm < 0] = 0
            minus_dm[minus_dm < 0] = 0
            tr = calc_atr(high, low, close, 1)
            plus_di = 100 * (plus_dm.rolling(period).mean() / tr)
            minus_di = 100 * (minus_dm.rolling(period).mean() / tr)
            dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di + 1e-10)
            return dx.rolling(period).mean()
        
        self.adx = self.I(calc_adx, high, low, close, 14)
        
        # Stochastic
        def calc_stoch(high, low, close, period=14):
            h, l, c = pd.Series(high), pd.Series(low), pd.Series(close)
            lowest_low = l.rolling(period).min()
            highest_high = h.rolling(period).max()
            return 100 * (c - lowest_low) / (highest_high - lowest_low + 1e-10)
        
        self.stoch = self.I(calc_stoch, high, low, close, 14)
    
    def _initialize_population(self) -> List[Gene]:
        """Inicializar población de genes con valores más permisivos"""
        population = []
        for _ in range(self.GenerationSize):
            gene = Gene(
                lookback_period=np.random.randint(3, 21),
                min_range=0.0001 + np.random.random() * 0.5,  # Más permisivo
                stop_loss_multiplier=0.5 + np.random.random() * 2.5,
                take_profit_multiplier1=1.5 + np.random.random() * 3.5,
                take_profit_multiplier2=3.0 + np.random.random() * 7.0,
                partial_close_percent=25 + np.random.randint(0, 51),
                atr_period=7 + np.random.randint(0, 24),
                atr_multiplier=0.1 + np.random.random() * 0.5,  # Más permisivo
                ma_period=20 + np.random.randint(0, 181),
                volume_multiplier=0.8 + np.random.random() * 1.5,
                aggressiveness=0.5 + np.random.random() * 1.8,
                max_trades_per_day=3 + np.random.randint(0, 8),
                dynamic_stop_multiplier=1.0 + np.random.random() * 2.0,
                time_based_stop_minutes=30 + np.random.randint(0, 211)
            )
            population.append(gene)
        return population
    
    def _select_best_gene(self) -> Gene:
        """Seleccionar el mejor gen de la población"""
        if not self.gene_population:
            return self._initialize_population()[0]
        
        # Ordenar por fitness
        sorted_pop = sorted(self.gene_population, key=lambda g: g.fitness, reverse=True)
        return sorted_pop[0]
    
    def _extract_market_features(self) -> np.ndarray:
        """Extraer 25 features del mercado para la red neuronal"""
        features = np.zeros(25)
        
        try:
            close = self.data.Close[-1]
            high = self.data.High[-1]
            low = self.data.Low[-1]
            
            # 1. Precio normalizado
            features[0] = (close - low) / (high - low + 1e-10)
            
            # 2. ATR normalizado
            features[1] = self.atr[-1] / close if not pd.isna(self.atr[-1]) else 0
            
            # 3. RSI
            features[2] = self.rsi[-1] / 100.0 if not pd.isna(self.rsi[-1]) else 0.5
            
            # 4. MACD
            features[3] = self.macd[-1] / close if not pd.isna(self.macd[-1]) else 0
            
            # 5. Posición en Bollinger Bands
            bb_range = self.bb_upper[-1] - self.bb_lower[-1]
            if not pd.isna(bb_range) and bb_range > 0:
                features[4] = (close - self.bb_lower[-1]) / bb_range
            
            # 6. Ancho de Bollinger Bands
            if not pd.isna(self.ema50[-1]):
                features[5] = bb_range / self.ema50[-1] if self.ema50[-1] > 0 else 0
            
            # 7. ADX
            features[6] = self.adx[-1] / 100.0 if not pd.isna(self.adx[-1]) else 0
            
            # 8. Stochastic
            features[7] = self.stoch[-1] / 100.0 if not pd.isna(self.stoch[-1]) else 0.5
            
            # 9. Volumen relativo
            if len(self.data.Volume) >= 20:
                avg_vol = np.mean(self.data.Volume[-20:-1])
                features[8] = min(self.data.Volume[-1] / (avg_vol + 1), 3.0) / 3.0
            
            # 10. Tendencia (EMA)
            if not pd.isna(self.ema50[-1]):
                features[9] = (close - self.ema50[-1]) / close
            
            # 11. Momentum 5 períodos
            if len(self.data.Close) >= 6:
                features[10] = (close - self.data.Close[-6]) / self.data.Close[-6]
            
            # 12-13. Hora y día (normalizado)
            current_time = self.data.index[-1]
            features[11] = current_time.hour / 24.0
            features[12] = current_time.dayofweek / 7.0
            
            # 14. Volatilidad reciente
            if len(self.data.High) >= 11:
                recent_high = np.max(self.data.High[-11:-1])
                recent_low = np.min(self.data.Low[-11:-1])
                features[13] = (recent_high - recent_low) / close
            
            # 15. Posición en rango diario
            day_high = np.max(self.data.High[-24:]) if len(self.data.High) >= 24 else high
            day_low = np.min(self.data.Low[-24:]) if len(self.data.Low) >= 24 else low
            day_range = day_high - day_low
            features[14] = (close - day_low) / (day_range + 1e-10)
            
            # 16. Sesión de trading
            features[15] = 1.0 if 9 <= current_time.hour <= 16 else 0.0
            
            # 17. Patrón de velas
            candle_pattern = self._detect_candle_pattern()
            features[16] = 1.0 if candle_pattern == 'bullish' else (0.0 if candle_pattern == 'bearish' else 0.5)
            
            # 18. Perfil de volumen
            features[17] = self._calculate_volume_profile()
            
            # 19. Estructura de mercado
            features[18] = self._analyze_market_structure()
            
            # 20. Momentum 20 períodos
            if len(self.data.Close) >= 21:
                features[19] = (close - self.data.Close[-21]) / self.data.Close[-21]
            
            # 21-25. Features adicionales
            if not pd.isna(self.ema200[-1]):
                features[20] = 1.0 if close > self.ema200[-1] else 0.0
            
            # Distancia a EMA50
            if not pd.isna(self.ema50[-1]):
                features[21] = abs(close - self.ema50[-1]) / self.ema50[-1]
            
            # Cruce de EMAs
            if not pd.isna(self.ema50[-1]) and not pd.isna(self.ema200[-1]):
                features[22] = 1.0 if self.ema50[-1] > self.ema200[-1] else 0.0
            
            # Rangos de precio
            features[23] = (high - low) / close
            
            # Volumen tendencia
            if len(self.data.Volume) >= 10:
                features[24] = 1.0 if self.data.Volume[-1] > np.mean(self.data.Volume[-10:-1]) else 0.0
            
        except Exception as e:
            print(f"⚠️ Error extrayendo features: {e}")
            features = np.zeros(25)
        
        return features
    
    def _detect_candle_pattern(self) -> str:
        """Detectar patrones de velas simples"""
        if len(self.data) < 3:
            return 'neutral'
        
        open0, close0 = self.data.Open[-1], self.data.Close[-1]
        open1, close1 = self.data.Open[-2], self.data.Close[-2]
        high0, low0 = self.data.High[-1], self.data.Low[-1]
        
        body0 = abs(close0 - open0)
        body1 = abs(close1 - open1)
        
        # Engulfing Bullish
        if close1 < open1 and close0 > open0 and open0 < close1 and close0 > open1:
            return 'bullish'
        
        # Engulfing Bearish
        if close1 > open1 and close0 < open0 and open0 > close1 and close0 < open1:
            return 'bearish'
        
        # Hammer
        lower_shadow = min(open0, close0) - low0
        upper_shadow = high0 - max(open0, close0)
        if lower_shadow > body0 * 2 and upper_shadow < body0 * 0.3:
            return 'bullish'
        
        # Shooting Star
        if upper_shadow > body0 * 2 and lower_shadow < body0 * 0.3:
            return 'bearish'
        
        return 'neutral'
    
    def _calculate_volume_profile(self) -> float:
        """Calcular perfil de volumen simplificado"""
        try:
            if len(self.data.Volume) < 50:
                return 0.5
            
            volumes = np.array(self.data.Volume[-50:])
            prices = np.array(self.data.Close[-50:])
            current_price = self.data.Close[-1]
            
            # POC (Point of Control) - precio con más volumen
            price_min = prices.min()
            price_max = prices.max()
            price_levels = np.linspace(price_min, price_max, 10)
            level_volumes = np.zeros(10)
            
            for i, price in enumerate(prices):
                level_idx = int((price - price_min) / (price_max - price_min + 1e-10) * 9)
                level_idx = max(0, min(9, level_idx))
                level_volumes[level_idx] += volumes[i]
            
            poc_idx = np.argmax(level_volumes)
            poc_price = price_levels[poc_idx]
            
            # Posición relativa al POC
            return (current_price - poc_price) / (price_max - price_min + 1e-10)
        except:
            return 0.5
    
    def _analyze_market_structure(self) -> float:
        """Analizar estructura de mercado (HH, HL, LH, LL)"""
        try:
            if len(self.data.High) < 20:
                return 0.5
            
            highs = np.array(self.data.High[-20:])
            lows = np.array(self.data.Low[-20:])
            
            higher_highs = 0
            lower_lows = 0
            
            for i in range(2, 18):
                # Higher High
                if (highs[i] > highs[i-1] and highs[i] > highs[i-2] and 
                    highs[i] > highs[i+1] and highs[i] > highs[i+2]):
                    if i < 10 and highs[i] > highs[i+5]:
                        higher_highs += 1
                
                # Lower Low
                if (lows[i] < lows[i-1] and lows[i] < lows[i-2] and 
                    lows[i] < lows[i+1] and lows[i] < lows[i+2]):
                    if i < 10 and lows[i] < lows[i+5]:
                        lower_lows += 1
            
            if higher_highs > lower_lows + 1:
                return 1.0  # Uptrend
            elif lower_lows > higher_highs + 1:
                return 0.0  # Downtrend
            else:
                return 0.5  # Lateral
        except:
            return 0.5
    
    def next(self):
        """Lógica principal en cada barra"""
        # Nuevo día
        current_date = self.data.index[-1].date()
        if self.last_day != current_date:
            self.daily_trades = 0
            self.daily_pnl = 0
            self.start_day_balance = self.equity
            self.last_day = current_date
        
        # Control de pérdida diaria
        self.daily_pnl = self.equity - self.start_day_balance
        if (self.daily_pnl / self.start_day_balance * 100) <= -self.MaxDailyLoss:
            if self.position:
                self.position.close()
            return
        
        # Aprendizaje periódico (cada 100 barras)
        if self.EnableLearning and len(self.data) - self.last_learning_time >= 100:
            self._perform_learning()
            self.last_learning_time = len(self.data)
        
        # Gestión de posición existente
        if self.position:
            self._manage_position()
            return
        
        # Evaluar entrada con IA
        self._evaluate_entry()
    
    def _evaluate_entry(self):
        """Evaluar entrada usando Red Neuronal"""
        # Extraer features
        features = self._extract_market_features()
        
        # Predicción de la red neuronal
        predictions = self.neural_net.forward(features)
        
        # predictions[0]=BUY, [1]=SELL, [2]=HOLD
        confidence = max(predictions[0], predictions[1])
        
        # Log de predicciones (cada 10 barras o si es señal fuerte)
        if self.VerboseLogging or len(self.data) % 10 == 0 or confidence > self.ConfidenceThreshold:
            print(f"📊 Predicciones IA - BUY: {predictions[0]*100:.1f}% | "
                  f"SELL: {predictions[1]*100:.1f}% | HOLD: {predictions[2]*100:.1f}%")
        
        # Verificar filtros de genes
        if not self._check_gene_filters():
            if self.VerboseLogging and confidence > self.ConfidenceThreshold:
                print(f"   ⚠️ Señal bloqueada por filtros (conf: {confidence*100:.1f}%)")
            return
        
        # Señal LONG
        if predictions[0] > self.ConfidenceThreshold and predictions[0] > predictions[1]:
            print(f"\n🟢 SEÑAL LONG - Confianza: {predictions[0]*100:.1f}%")
            self._open_long_position(features, predictions[0])
        
        # Señal SHORT
        elif predictions[1] > self.ConfidenceThreshold and predictions[1] > predictions[0]:
            print(f"\n🔴 SEÑAL SHORT - Confianza: {predictions[1]*100:.1f}%")
            self._open_short_position(features, predictions[1])
        
        # Log si estamos cerca del umbral
        elif self.VerboseLogging and confidence > self.ConfidenceThreshold * 0.9:
            print(f"   ⚪ Cerca del umbral - BUY: {predictions[0]*100:.1f}%, SELL: {predictions[1]*100:.1f}%")
    
    def _check_gene_filters(self) -> bool:
        """Verificar filtros del gen actual"""
        # Filtro ATR
        if self.UseATRFilter:
            atr_val = self.atr[-1]
            min_required = self.current_gene.min_range * self.current_gene.atr_multiplier
            if pd.isna(atr_val) or atr_val < min_required:
                if self.VerboseLogging:
                    print(f"   ❌ Filtro ATR: {atr_val:.5f} < {min_required:.5f}")
                return False
        
        # Filtro de trades diarios
        if self.UseTradesPerDayLimit:
            if self.daily_trades >= self.current_gene.max_trades_per_day:
                if self.VerboseLogging:
                    print(f"   ❌ Límite diario: {self.daily_trades}/{self.current_gene.max_trades_per_day}")
                return False
        
        return True
    
    def _open_long_position(self, features: np.ndarray, confidence: float):
        """Abrir posición LONG"""
        price = self.data.Close[-1]
        atr_val = self.atr[-1]
        
        if pd.isna(atr_val):
            return
        
        # Stop Loss dinámico
        if self.UseDynamicStop:
            stop_distance = atr_val * self.VolatilityMultiplier * self.current_gene.dynamic_stop_multiplier
        else:
            stop_distance = self.current_gene.stop_loss_multiplier * atr_val
        
        # Stop en estructura (soporte)
        if self.UseStructureStop:
            support = self._find_nearest_support()
            if support > 0 and (price - support) < stop_distance:
                stop_distance = price - support + 2
        
        stop_loss = price - stop_distance
        
        # Take Profits
        tp1 = price + (stop_distance * self.current_gene.take_profit_multiplier1)
        tp2 = price + (stop_distance * self.current_gene.take_profit_multiplier2)
        
        # Calcular tamaño de posición
        size = self._calculate_position_size(stop_distance, confidence)
        
        if size >= 1:  # Debe ser al menos 1 contrato
            self.buy(size=size, sl=stop_loss, tp=tp2)
            self.entry_price = price
            self.stop_loss = stop_loss
            self.tp1_price = tp1
            self.tp2_price = tp2
            self.entry_time = len(self.data)
            self.tp1_hit = False
            self.daily_trades += 1
            
            # Guardar en memoria
            self._save_trade_to_memory(1, features, price)
            
            print(f"   ✅ LONG abierto - Size: {size} contratos | SL: {stop_loss:.2f} | TP1: {tp1:.2f} | TP2: {tp2:.2f}")
        else:
            print(f"   ⚠️ Tamaño insuficiente: {size} (mínimo 1 contrato)")
    
    def _open_short_position(self, features: np.ndarray, confidence: float):
        """Abrir posición SHORT"""
        price = self.data.Close[-1]
        atr_val = self.atr[-1]
        
        if pd.isna(atr_val):
            return
        
        # Stop Loss dinámico
        if self.UseDynamicStop:
            stop_distance = atr_val * self.VolatilityMultiplier * self.current_gene.dynamic_stop_multiplier
        else:
            stop_distance = self.current_gene.stop_loss_multiplier * atr_val
        
        # Stop en estructura (resistencia)
        if self.UseStructureStop:
            resistance = self._find_nearest_resistance()
            if resistance > 0 and (resistance - price) < stop_distance:
                stop_distance = resistance - price + 2
        
        stop_loss = price + stop_distance
        
        # Take Profits
        tp1 = price - (stop_distance * self.current_gene.take_profit_multiplier1)
        tp2 = price - (stop_distance * self.current_gene.take_profit_multiplier2)
        
        # Calcular tamaño de posición
        size = self._calculate_position_size(stop_distance, confidence)
        
        if size >= 1:  # Debe ser al menos 1 contrato
            self.sell(size=size, sl=stop_loss, tp=tp2)
            self.entry_price = price
            self.stop_loss = stop_loss
            self.tp1_price = tp1
            self.tp2_price = tp2
            self.entry_time = len(self.data)
            self.tp1_hit = False
            self.daily_trades += 1
            
            # Guardar en memoria
            self._save_trade_to_memory(-1, features, price)
            
            print(f"   ✅ SHORT abierto - Size: {size} contratos | SL: {stop_loss:.2f} | TP1: {tp1:.2f} | TP2: {tp2:.2f}")
        else:
            print(f"   ⚠️ Tamaño insuficiente: {size} (mínimo 1 contrato)")
    
    def _find_nearest_support(self) -> float:
        """Encontrar nivel de soporte más cercano"""
        if len(self.data.Low) < 50:
            return 0
        
        lows = np.array(self.data.Low[-50:])
        current_price = self.data.Close[-1]
        nearest_support = 0
        
        for i in range(5, 45):
            # Buscar swing low
            if (lows[i] < lows[i-1] and lows[i] < lows[i-2] and
                lows[i] < lows[i+1] and lows[i] < lows[i+2] and
                lows[i] < current_price):
                if nearest_support == 0 or lows[i] > nearest_support:
                    nearest_support = lows[i]
        
        return nearest_support
    
    def _find_nearest_resistance(self) -> float:
        """Encontrar nivel de resistencia más cercano"""
        if len(self.data.High) < 50:
            return 0
        
        highs = np.array(self.data.High[-50:])
        current_price = self.data.Close[-1]
        nearest_resistance = 999999
        
        for i in range(5, 45):
            # Buscar swing high
            if (highs[i] > highs[i-1] and highs[i] > highs[i-2] and
                highs[i] > highs[i+1] and highs[i] > highs[i+2] and
                highs[i] > current_price):
                if highs[i] < nearest_resistance:
                    nearest_resistance = highs[i]
        
        return nearest_resistance if nearest_resistance < 999999 else 0
    
    def _calculate_position_size(self, stop_distance: float, confidence: float) -> float:
        """Calcular tamaño de posición basado en riesgo y confianza"""
        if stop_distance <= 0:
            return 0
        
        # Riesgo base
        risk_amount = self.equity * (self.RiskPercentage / 100.0)
        
        # Ajustar por confianza (70% a 130%)
        risk_amount *= (0.7 + confidence * 0.6)
        
        # Ajustar por agresividad del gen
        risk_amount *= self.current_gene.aggressiveness
        
        # Calcular tamaño
        # Para futuros: risk_amount / stop_distance
        size = risk_amount / stop_distance
        
        # IMPORTANTE: backtesting.py requiere:
        # - Números enteros >= 1 (número de contratos)
        # - O fracciones 0 < size < 1 (fracción del equity)
        
        # Redondear a entero más cercano
        size = round(size)
        
        # Mínimo 1 contrato
        size = max(1, size)
        
        # Máximo 10 contratos para seguridad
        size = min(10, size)
        
        return int(size)
    
    def _manage_position(self):
        """Gestionar posición abierta con trailing stop y TP parcial"""
        if not self.position:
            return
        
        current_price = self.data.Close[-1]
        atr_val = self.atr[-1]
        
        if pd.isna(atr_val):
            return
        
        # Calcular distancia del stop usando el valor guardado
        stop_distance = abs(self.entry_price - self.stop_loss)
        
        # Verificar si alcanzó TP1 (cierre parcial simulado)
        if not self.tp1_hit:
            tp1_reached = (self.position.is_long and current_price >= self.tp1_price) or \
                         (self.position.is_short and current_price <= self.tp1_price)
            
            if tp1_reached:
                self.tp1_hit = True
                # Mover stop a breakeven
                self.stop_loss = self.entry_price
                print(f"   🎯 TP1 alcanzado - Stop movido a BE: {self.stop_loss:.2f}")
        
        # Trailing stop dinámico después de TP1
        if self.tp1_hit and self.UseDynamicStop:
            trail_distance = atr_val * self.VolatilityMultiplier
            
            if self.position.is_long:
                profit_points = current_price - self.entry_price
                if profit_points > trail_distance * 2:
                    new_stop = current_price - trail_distance
                    if new_stop > self.stop_loss:
                        self.stop_loss = new_stop
                        print(f"   🎯 Trailing stop actualizado: {self.stop_loss:.2f}")
            
            elif self.position.is_short:
                profit_points = self.entry_price - current_price
                if profit_points > trail_distance * 2:
                    new_stop = current_price + trail_distance
                    if new_stop < self.stop_loss:
                        self.stop_loss = new_stop
                        print(f"   🎯 Trailing stop actualizado: {self.stop_loss:.2f}")
        
        # Verificar stop loss manual
        if self.position.is_long and current_price <= self.stop_loss:
            self.position.close()
            print(f"   ❌ Stop Loss alcanzado - Cerrando LONG en {current_price:.2f}")
            return
        
        if self.position.is_short and current_price >= self.stop_loss:
            self.position.close()
            print(f"   ❌ Stop Loss alcanzado - Cerrando SHORT en {current_price:.2f}")
            return
        
        # Stop por tiempo
        if self.entry_time is not None:
            bars_in_trade = len(self.data) - self.entry_time
            max_bars = self.current_gene.time_based_stop_minutes // 5  # Asumiendo 5min por barra
            if bars_in_trade >= max_bars:
                self.position.close()
                print(f"   ⏰ Posición cerrada por tiempo ({bars_in_trade} barras)")
    
    def _save_trade_to_memory(self, direction: int, features: np.ndarray, entry_price: float):
        """Guardar trade en memoria para aprendizaje"""
        current_time = self.data.index[-1]
        atr_val = self.atr[-1]
        
        trade_mem = TradeMemory(
            timestamp=current_time,
            entry_price=entry_price,
            exit_price=0,  # Se completará al cerrar
            profit=0,
            direction=direction,
            market_features=features,
            was_winner=False,
            atr_at_entry=atr_val if not pd.isna(atr_val) else 0,
            hour_of_day=current_time.hour,
            day_of_week=current_time.dayofweek
        )
        
        self.trade_history.append(trade_mem)
        
        # Limitar memoria
        if len(self.trade_history) > self.LearningMemory:
            self.trade_history = self.trade_history[-self.LearningMemory:]
    
    def _perform_learning(self):
        """Ciclo de aprendizaje: entrenar red neuronal y evolucionar genes"""
        if len(self.trade_history) < 15:
            return
        
        print(f"\n🧠 === CICLO DE APRENDIZAJE (Gen: {self.current_generation}) ===")
        
        # Entrenar red neuronal
        self._train_neural_network()
        
        # Evolucionar población de genes
        self._evolve_gene_population()
        
        # Seleccionar mejor gen
        best_gene = self._select_best_gene()
        
        if best_gene.fitness > self.current_gene.fitness * 1.08:
            print(f"   🎯 Nuevo gen superior - Fitness: {best_gene.fitness:.2f} vs {self.current_gene.fitness:.2f}")
            self.current_gene = best_gene
            self.current_generation += 1
        
        # Estadísticas
        win_rate = self._calculate_win_rate()
        print(f"   ✅ Aprendizaje completado - WR: {win_rate:.1f}% | Trades: {len(self.trade_history)}")
    
    def _train_neural_network(self):
        """Entrenar red neuronal con histórico de trades"""
        history_size = len(self.trade_history)
        train_size = min(history_size, self.LearningMemory)
        
        print(f"   📚 Entrenando red neuronal con {train_size} trades...")
        
        epochs = 5
        total_error = 0
        
        for epoch in range(epochs):
            total_error = 0
            correct = 0
            
            for trade in self.trade_history[-train_size:]:
                # Preparar target
                target = np.zeros(3)
                if trade.was_winner:
                    if trade.direction == 1:
                        target[0] = 1.0  # BUY correcto
                    else:
                        target[1] = 1.0  # SELL correcto
                else:
                    target[2] = 0.8  # HOLD era mejor
                    if trade.direction == 1:
                        target[1] = 0.2
                    else:
                        target[0] = 0.2
                
                # Forward pass
                output = self.neural_net.forward(trade.market_features)
                
                # Calcular error
                error = np.sum((target - output) ** 2)
                total_error += error
                
                # Verificar predicción
                if np.argmax(output) == np.argmax(target):
                    correct += 1
                
                # Backward pass
                self.neural_net.backward(target)
            
            if epoch % 2 == 0:
                accuracy = correct / train_size * 100
                avg_error = total_error / train_size
                print(f"      Época {epoch+1} | Error: {avg_error:.6f} | Precisión: {accuracy:.1f}%")
    
    def _evolve_gene_population(self):
        """Evolucionar población usando algoritmo genético"""
        print(f"   🧬 Evolucionando genes...")
        
        # Actualizar fitness de genes
        self._update_genes_fitness()
        
        # Ordenar por fitness
        self.gene_population.sort(key=lambda g: g.fitness, reverse=True)
        
        # Elitismo
        elite_count = int(self.GenerationSize * self.ElitismRate)
        new_population = self.gene_population[:elite_count].copy()
        
        # Crossover y mutación
        for _ in range(self.GenerationSize - elite_count):
            parent1 = self.gene_population[np.random.randint(0, elite_count)]
            parent2 = self.gene_population[np.random.randint(0, elite_count)]
            
            child = self._crossover(parent1, parent2)
            
            if np.random.random() < self.MutationRate:
                self._mutate(child)
            
            new_population.append(child)
        
        self.gene_population = new_population
        print(f"      Elite: {elite_count} | Mejor fitness: {self.gene_population[0].fitness:.2f}")
    
    def _update_genes_fitness(self):
        """Actualizar fitness de cada gen basado en histórico"""
        history_size = len(self.trade_history)
        if history_size < 5:
            return
        
        eval_size = min(history_size, 60)
        
        for gene in self.gene_population:
            profit = 0
            loss = 0
            wins = 0
            losses = 0
            trades = 0
            
            for trade in self.trade_history[-eval_size:]:
                # Verificar si el gen hubiera tomado este trade
                if self._evaluate_gene_against_trade(gene, trade):
                    trades += 1
                    if trade.was_winner:
                        wins += 1
                        profit += trade.profit
                    else:
                        losses += 1
                        loss += abs(trade.profit)
            
            if trades > 0:
                gene.trades_count = trades
                gene.win_rate = wins / trades * 100
                gene.profit_factor = profit / (loss + 1e-10)
                
                net_profit = profit - loss
                win_rate_score = gene.win_rate / 100.0
                pf_score = min(gene.profit_factor / 3.0, 1.0)
                trade_score = min(trades / 30.0, 1.0)
                
                gene.fitness = (net_profit * 0.35 + 
                               win_rate_score * 120 * 0.25 + 
                               pf_score * 80 * 0.20 + 
                               trade_score * 40 * 0.20)
            else:
                gene.fitness = -15
    
    def _evaluate_gene_against_trade(self, gene: Gene, trade: TradeMemory) -> bool:
        """Verificar si un gen hubiera tomado este trade"""
        if trade.atr_at_entry < gene.min_range * gene.atr_multiplier:
            return False
        if trade.hour_of_day < 8 or trade.hour_of_day > 18:
            return False
        return True
    
    def _crossover(self, parent1: Gene, parent2: Gene) -> Gene:
        """Cruzar dos genes para crear hijo"""
        return Gene(
            lookback_period=parent1.lookback_period if np.random.random() < 0.5 else parent2.lookback_period,
            min_range=(parent1.min_range + parent2.min_range) / 2.0,
            stop_loss_multiplier=parent1.stop_loss_multiplier if np.random.random() < 0.5 else parent2.stop_loss_multiplier,
            take_profit_multiplier1=(parent1.take_profit_multiplier1 + parent2.take_profit_multiplier1) / 2.0,
            take_profit_multiplier2=(parent1.take_profit_multiplier2 + parent2.take_profit_multiplier2) / 2.0,
            partial_close_percent=(parent1.partial_close_percent + parent2.partial_close_percent) / 2.0,
            atr_period=parent1.atr_period if np.random.random() < 0.5 else parent2.atr_period,
            atr_multiplier=(parent1.atr_multiplier + parent2.atr_multiplier) / 2.0,
            ma_period=parent1.ma_period if np.random.random() < 0.5 else parent2.ma_period,
            volume_multiplier=(parent1.volume_multiplier + parent2.volume_multiplier) / 2.0,
            aggressiveness=(parent1.aggressiveness + parent2.aggressiveness) / 2.0,
            max_trades_per_day=parent1.max_trades_per_day if np.random.random() < 0.5 else parent2.max_trades_per_day,
            dynamic_stop_multiplier=(parent1.dynamic_stop_multiplier + parent2.dynamic_stop_multiplier) / 2.0,
            time_based_stop_minutes=parent1.time_based_stop_minutes if np.random.random() < 0.5 else parent2.time_based_stop_minutes
        )
    
    def _mutate(self, gene: Gene):
        """Mutar gen aleatoriamente"""
        mutation_type = np.random.randint(0, 14)
        mutation_factor = 0.8 + np.random.random() * 0.4
        
        if mutation_type == 0:
            gene.lookback_period = np.random.randint(3, 21)
        elif mutation_type == 1:
            gene.min_range *= mutation_factor
        elif mutation_type == 2:
            gene.stop_loss_multiplier *= mutation_factor
        elif mutation_type == 3:
            gene.take_profit_multiplier1 *= mutation_factor
        elif mutation_type == 4:
            gene.take_profit_multiplier2 *= mutation_factor
        elif mutation_type == 5:
            gene.partial_close_percent = 25 + np.random.randint(0, 51)
        elif mutation_type == 6:
            gene.atr_period = 7 + np.random.randint(0, 24)
        elif mutation_type == 7:
            gene.atr_multiplier *= mutation_factor
        elif mutation_type == 8:
            gene.ma_period = 20 + np.random.randint(0, 181)
        elif mutation_type == 9:
            gene.volume_multiplier *= mutation_factor
        elif mutation_type == 10:
            gene.aggressiveness *= mutation_factor
        elif mutation_type == 11:
            gene.max_trades_per_day = 3 + np.random.randint(0, 8)
        elif mutation_type == 12:
            gene.dynamic_stop_multiplier *= mutation_factor
        elif mutation_type == 13:
            gene.time_based_stop_minutes = 30 + np.random.randint(0, 211)
    
    def _calculate_win_rate(self) -> float:
        """Calcular win rate de trades en memoria"""
        if not self.trade_history:
            return 0
        
        winners = sum(1 for t in self.trade_history if t.was_winner)
        return winners / len(self.trade_history) * 100
    
    def on_trade_close(self, trade):
        """Callback cuando se cierra un trade (actualizar memoria)"""
        if len(self.trade_history) > 0:
            # Actualizar último trade con resultado
            last_trade = self.trade_history[-1]
            last_trade.exit_price = trade.exit_price
            last_trade.profit = trade.pl
            last_trade.was_winner = trade.pl > 0
            
            # Actualizar estadísticas globales
            if trade.pl > 0:
                self.total_wins += 1
            else:
                self.total_losses += 1
            
            emoji = "✅💰" if trade.pl > 0 else "❌📉"
            print(f"{emoji} Trade cerrado - P&L: ${trade.pl:.2f} | Total: {self.total_wins}W / {self.total_losses}L")
