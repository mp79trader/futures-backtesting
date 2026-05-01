"""
Convertidor automático de estrategias MQL5 a Python (backtesting.py)
Analiza archivos .mq5 y genera código Python equivalente
"""
import re
from pathlib import Path
from typing import Dict, List, Tuple

class MQL5ToPythonConverter:
    """Convierte estrategias MQL5 a Python para backtesting.py"""
    
    def __init__(self):
        self.indicators = []
        self.inputs = {}
        self.variables = {}
        self.init_code = []
        self.signal_code = []
        
    def parse_mql5_file(self, mql5_path: str) -> Dict:
        """
        Analiza un archivo MQL5 y extrae componentes
        
        Args:
            mql5_path: Ruta al archivo .mq5
            
        Returns:
            Diccionario con componentes extraídos
        """
        with open(mql5_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extraer información
        strategy_name = self._extract_strategy_name(mql5_path)
        inputs = self._extract_inputs(content)
        indicators = self._extract_indicators(content)
        signals = self._extract_signals(content)
        
        return {
            'name': strategy_name,
            'inputs': inputs,
            'indicators': indicators,
            'signals': signals,
            'original_code': content
        }
    
    def _extract_strategy_name(self, filepath: str) -> str:
        """Extrae el nombre de la estrategia del archivo"""
        return Path(filepath).stem
    
    def _extract_inputs(self, content: str) -> Dict:
        """Extrae parámetros input del código MQL5"""
        inputs = {}
        
        # Buscar líneas input
        input_pattern = r'input\s+(\w+)\s+(\w+)\s*=\s*([^;]+);'
        matches = re.finditer(input_pattern, content)
        
        for match in matches:
            type_mql5, name, value = match.groups()
            
            # Convertir tipo MQL5 a Python
            type_python = self._convert_type(type_mql5)
            
            # Limpiar valor
            value = value.strip()
            if type_mql5 in ['int', 'double']:
                try:
                    value = float(value) if '.' in value else int(value)
                except:
                    value = 0
            elif type_mql5 == 'bool':
                value = value.lower() == 'true'
            else:
                value = value.strip('"\'')
            
            inputs[name] = {
                'type': type_python,
                'value': value,
                'original_type': type_mql5
            }
        
        return inputs
    
    def _extract_indicators(self, content: str) -> List[Dict]:
        """Extrae indicadores utilizados"""
        indicators = []
        
        # Patrones comunes de indicadores en MQL5
        indicator_patterns = {
            'iMA': {'name': 'EMA/SMA', 'params': ['symbol', 'period', 'ma_period', 'shift', 'method', 'price']},
            'iRSI': {'name': 'RSI', 'params': ['symbol', 'period', 'rsi_period', 'price']},
            'iATR': {'name': 'ATR', 'params': ['symbol', 'period', 'atr_period']},
            'iMACD': {'name': 'MACD', 'params': ['symbol', 'period', 'fast', 'slow', 'signal', 'price']},
            'iBands': {'name': 'Bollinger Bands', 'params': ['symbol', 'period', 'bb_period', 'deviation', 'shift', 'price']},
            'iStochastic': {'name': 'Stochastic', 'params': ['symbol', 'period', 'k_period', 'd_period', 'slowing']},
        }
        
        for pattern, info in indicator_patterns.items():
            if pattern in content:
                # Buscar todas las ocurrencias
                matches = re.finditer(rf'{pattern}\s*\([^)]+\)', content)
                for match in matches:
                    indicators.append({
                        'type': pattern,
                        'name': info['name'],
                        'code': match.group(0)
                    })
        
        return indicators
    
    def _extract_signals(self, content: str) -> Dict:
        """Extrae lógica de señales de trading de forma inteligente"""
        signals = {
            'long': [],
            'short': [],
            'conditions': [],
            'raw_buy': [],
            'raw_sell': []
        }
        
        # Buscar función GetEntrySignal o similar
        entry_function_pattern = r'(?:ENUM_ORDER_TYPE|int)\s+Get(?:Entry)?Signal\s*\([^)]*\)\s*{([^}]+(?:{[^}]*}[^}]*)*?)}'
        entry_match = re.search(entry_function_pattern, content, re.DOTALL)
        
        if entry_match:
            entry_code = entry_match.group(1)
            
            # Extraer condiciones de compra (antes de return ORDER_TYPE_BUY)
            buy_pattern = r'if\s*\(([^{]+)\)\s*{[^}]*return\s+ORDER_TYPE_BUY'
            buy_matches = re.finditer(buy_pattern, entry_code, re.DOTALL)
            
            for match in buy_matches:
                condition = match.group(1).strip()
                # Limpiar y guardar
                clean_cond = self._clean_condition(condition)
                signals['long'].append(clean_cond)
                signals['raw_buy'].append(condition)
            
            # Extraer condiciones de venta (antes de return ORDER_TYPE_SELL)
            sell_pattern = r'if\s*\(([^{]+)\)\s*{[^}]*return\s+ORDER_TYPE_SELL'
            sell_matches = re.finditer(sell_pattern, entry_code, re.DOTALL)
            
            for match in sell_matches:
                condition = match.group(1).strip()
                # Limpiar y guardar
                clean_cond = self._clean_condition(condition)
                signals['short'].append(clean_cond)
                signals['raw_sell'].append(condition)
        
        # Si no encontró nada, buscar patrones simples
        if not signals['long'] and not signals['short']:
            if 'ORDER_TYPE_BUY' in content or 'OP_BUY' in content:
                signals['long'].append('True  # TODO: Implementar condición de compra')
            
            if 'ORDER_TYPE_SELL' in content or 'OP_SELL' in content:
                signals['short'].append('True  # TODO: Implementar condición de venta')
        
        return signals
    
    def _clean_condition(self, condition: str) -> str:
        """Limpia y convierte condición MQL5 a Python"""
        # Eliminar saltos de línea y espacios extra
        condition = ' '.join(condition.split())
        
        # Reemplazos de operadores
        condition = condition.replace('&&', 'and')
        condition = condition.replace('||', 'or')
        condition = condition.replace('!=', '!=')
        condition = condition.replace('==', '==')
        
        # Convertir arrays MQL5 a Python
        # currentPrice -> price
        condition = condition.replace('currentPrice', 'price')
        
        # maxHigh -> self.highest[-1]
        condition = condition.replace('maxHigh', 'self.highest[-1]')
        condition = condition.replace('minLow', 'self.lowest[-1]')
        
        # rsi[0] -> self.rsi[-1]
        condition = re.sub(r'rsi\[0\]', 'self.rsi[-1]', condition)
        condition = re.sub(r'atr\[0\]', 'self.atr[-1]', condition)
        
        # ma50[0] -> self.ma50[-1] (si existe)
        condition = re.sub(r'ma50\[0\]', 'self.ma50[-1]', condition)
        condition = re.sub(r'ma200\[0\]', 'self.ma200[-1]', condition)
        
        # Comentarios de tendencia
        condition = re.sub(r'//.*$', '', condition)
        
        return condition.strip()
    
    def _convert_type(self, mql5_type: str) -> str:
        """Convierte tipo MQL5 a Python"""
        type_map = {
            'int': 'int',
            'double': 'float',
            'bool': 'bool',
            'string': 'str',
            'datetime': 'datetime',
            'color': 'str',
            'ENUM_TIMEFRAMES': 'str'
        }
        return type_map.get(mql5_type, 'object')
    
    def generate_python_strategy(self, parsed_data: Dict, output_path: str = None) -> str:
        """
        Genera código Python de la estrategia
        
        Args:
            parsed_data: Datos parseados del MQL5
            output_path: Ruta donde guardar el archivo (opcional)
            
        Returns:
            Código Python generado
        """
        strategy_name = parsed_data['name']
        inputs = parsed_data['inputs']
        indicators = parsed_data['indicators']
        signals = parsed_data['signals']
        
        # Generar código
        code = self._generate_header(strategy_name)
        code += self._generate_class_definition(strategy_name, inputs)
        code += self._generate_init_method(indicators)
        code += self._generate_next_method(signals)
        code += self._generate_helper_methods()
        
        # Guardar si se especifica ruta
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(code)
            print(f"✓ Estrategia generada: {output_path}")
        
        return code
    
    def _generate_header(self, strategy_name: str) -> str:
        """Genera header del archivo Python"""
        return f'''"""
{strategy_name} - Convertido automáticamente de MQL5
Generado por MQL5ToPythonConverter
"""
from backtesting import Strategy
import pandas as pd
import numpy as np

'''
    
    def _generate_class_definition(self, strategy_name: str, inputs: Dict) -> str:
        """Genera definición de clase con parámetros"""
        code = f"class {strategy_name}Strategy(Strategy):\n"
        code += "    # Parámetros de la estrategia (convertidos de inputs MQL5)\n"
        
        for name, info in inputs.items():
            value = info['value']
            if isinstance(value, str):
                value = f"'{value}'"
            code += f"    {name} = {value}\n"
        
        code += "\n"
        return code
    
    def _generate_init_method(self, indicators: List[Dict]) -> str:
        """Genera método init() con indicadores"""
        code = "    def init(self):\n"
        code += "        \"\"\"Inicializar indicadores\"\"\"\n"
        
        # Siempre generar RSI y ATR si están en los parámetros
        code += "        # RSI\n"
        code += "        def calc_rsi(prices, period=14):\n"
        code += "            delta = pd.Series(prices).diff()\n"
        code += "            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()\n"
        code += "            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()\n"
        code += "            rs = gain / loss\n"
        code += "            return 100 - (100 / (1 + rs))\n"
        code += "        \n"
        code += "        self.rsi = self.I(calc_rsi, self.data.Close, self.RSIPeriod)\n"
        code += "        \n"
        
        code += "        # ATR\n"
        code += "        def calc_atr(high, low, close, period=14):\n"
        code += "            h = pd.Series(high)\n"
        code += "            l = pd.Series(low)\n"
        code += "            c = pd.Series(close)\n"
        code += "            tr1 = h - l\n"
        code += "            tr2 = abs(h - c.shift())\n"
        code += "            tr3 = abs(l - c.shift())\n"
        code += "            tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)\n"
        code += "            return tr.rolling(window=period).mean()\n"
        code += "        \n"
        code += "        self.atr = self.I(calc_atr, self.data.High, self.data.Low, self.data.Close, self.ATRPeriod)\n"
        code += "        \n"
        
        # Rangos para breakout
        code += "        # Rangos para detección de breakout\n"
        code += "        self.highest = self.I(lambda x: pd.Series(x).rolling(self.LookbackPeriod).max(), self.data.High)\n"
        code += "        self.lowest = self.I(lambda x: pd.Series(x).rolling(self.LookbackPeriod).min(), self.data.Low)\n"
        code += "        \n"
        
        # MAs si se detectan en el código
        has_ma50 = any('ma50' in str(ind).lower() or 'MA50' in str(ind) for ind in indicators)
        has_ma200 = any('ma200' in str(ind).lower() or 'MA200' in str(ind) for ind in indicators)
        
        if has_ma50 or has_ma200:
            code += "        # Medias móviles para filtro de tendencia\n"
            if has_ma50:
                code += "        self.ma50 = self.I(lambda x: pd.Series(x).rolling(50).mean(), self.data.Close)\n"
            if has_ma200:
                code += "        self.ma200 = self.I(lambda x: pd.Series(x).rolling(200).mean(), self.data.Close)\n"
            code += "        \n"
        
        return code
    
    def _generate_next_method(self, signals: Dict) -> str:
        """Genera método next() con lógica de señales"""
        code = "    def next(self):\n"
        code += "        \"\"\"Lógica de trading en cada barra\"\"\"\n"
        
        # Si se extrajeron señales, generar código
        if signals['long'] or signals['short']:
            code += "        # Obtener valores actuales\n"
            code += "        price = self.data.Close[-1]\n\n"
            
            # Validar datos
            code += "        # Validar que los indicadores estén listos\n"
            code += "        if len(self.data) < 50:  # Esperar datos suficientes\n"
            code += "            return\n\n"
            
            # Señales LONG
            if signals['long']:
                code += "        # === SEÑAL DE COMPRA ===\n"
                code += "        # Condición extraída del MQL5:\n"
                for raw in signals.get('raw_buy', []):
                    code += f"        # Original: {raw[:80]}...\n" if len(raw) > 80 else f"        # Original: {raw}\n"
                
                for i, condition in enumerate(signals['long']):
                    if i == 0:
                        code += f"        if {condition}:\n"
                    else:
                        code += f"        elif {condition}:\n"
                    code += "            if not self.position:\n"
                    code += "                # TODO: Ajustar SL/TP según tu estrategia\n"
                    code += "                self.buy()\n\n"
            
            # Señales SHORT
            if signals['short']:
                code += "        # === SEÑAL DE VENTA ===\n"
                code += "        # Condición extraída del MQL5:\n"
                for raw in signals.get('raw_sell', []):
                    code += f"        # Original: {raw[:80]}...\n" if len(raw) > 80 else f"        # Original: {raw}\n"
                
                for i, condition in enumerate(signals['short']):
                    if i == 0:
                        code += f"        {'elif' if signals['long'] else 'if'} {condition}:\n"
                    else:
                        code += f"        elif {condition}:\n"
                    code += "            if not self.position:\n"
                    code += "                # TODO: Ajustar SL/TP según tu estrategia\n"
                    code += "                self.sell()\n\n"
        else:
            # Fallback si no se encontraron señales
            code += "        # TODO: Implementar lógica de señales de tu estrategia MQL5\n"
            code += "        # El convertidor no pudo extraer automáticamente las condiciones\n\n"
            code += "        price = self.data.Close[-1]\n"
            code += "        pass  # Implementar tu lógica aquí\n\n"
        
        return code
    
    def _generate_helper_methods(self) -> str:
        """Genera métodos auxiliares"""
        return """    def _calculate_position_size(self, stop_distance):
        \"\"\"Calcula tamaño de posición basado en riesgo\"\"\"
        # Implementar gestión de riesgo
        return 1
"""

    def convert_file(self, mql5_path: str, output_dir: str = None) -> str:
        """
        Convierte un archivo MQL5 completo a Python
        
        Args:
            mql5_path: Ruta al archivo .mq5
            output_dir: Directorio de salida (default: strategies/)
            
        Returns:
            Ruta del archivo generado
        """
        print(f"\n{'='*60}")
        print(f"CONVIRTIENDO: {Path(mql5_path).name}")
        print(f"{'='*60}\n")
        
        # Parsear archivo MQL5
        print("1. Analizando código MQL5...")
        parsed = self.parse_mql5_file(mql5_path)
        
        print(f"   ✓ Nombre: {parsed['name']}")
        print(f"   ✓ Inputs: {len(parsed['inputs'])}")
        print(f"   ✓ Indicadores: {len(parsed['indicators'])}")
        print(f"   ✓ Señales Long: {len(parsed['signals']['long'])}")
        print(f"   ✓ Señales Short: {len(parsed['signals']['short'])}")
        
        # Generar código Python
        print("\n2. Generando código Python...")
        
        if output_dir is None:
            output_dir = "strategies"
        
        Path(output_dir).mkdir(exist_ok=True)
        output_path = Path(output_dir) / f"{parsed['name'].lower()}_strategy.py"
        
        code = self.generate_python_strategy(parsed, str(output_path))
        
        print(f"\n{'='*60}")
        print(f"✓ CONVERSIÓN COMPLETADA")
        print(f"{'='*60}")
        print(f"Archivo generado: {output_path}")
        print(f"\nPróximos pasos:")
        print(f"1. Revisar el código generado")
        print(f"2. Ajustar lógica de señales si es necesario")
        print(f"3. Probar con: run_backtest(strategy={parsed['name']}Strategy)")
        
        return str(output_path)


def convert_mql5_strategy(mql5_path: str, output_dir: str = "strategies") -> str:
    """
    Función de conveniencia para convertir una estrategia MQL5
    
    Args:
        mql5_path: Ruta al archivo .mq5
        output_dir: Directorio de salida
        
    Returns:
        Ruta del archivo Python generado
    """
    converter = MQL5ToPythonConverter()
    return converter.convert_file(mql5_path, output_dir)
