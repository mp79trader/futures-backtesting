"""
Sistema automático de gestión de datos para futuros
Descarga y actualiza datos automáticamente
"""
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
import os
from pathlib import Path
import json

class AutoDataManager:
    """Gestor automático de datos históricos para futuros"""
    
    # Límites de Yahoo Finance por intervalo
    INTERVAL_LIMITS = {
        '1m': 7,      # 7 días
        '2m': 60,     # 60 días
        '5m': 60,     # 60 días
        '15m': 60,    # 60 días
        '30m': 60,    # 60 días
        '60m': 730,   # 2 años
        '1h': 730,    # 2 años
        '1d': 3650,   # 10 años
    }
    
    def __init__(self, data_dir='data'):
        """
        Args:
            data_dir: Directorio donde guardar los datos
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.metadata_file = self.data_dir / 'metadata.json'
        self.metadata = self._load_metadata()
    
    def _load_metadata(self):
        """Carga metadata de descargas previas"""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_metadata(self):
        """Guarda metadata de descargas"""
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)
    
    def _get_symbol_key(self, symbol, interval):
        """Genera clave única para símbolo + intervalo"""
        return f"{symbol}_{interval}"
    
    def _get_max_period(self, interval):
        """Obtiene el período máximo disponible para un intervalo"""
        days = self.INTERVAL_LIMITS.get(interval, 60)
        return days
    
    def _get_yahoo_symbol(self, symbol):
        """Convierte símbolo a formato Yahoo Finance"""
        symbol_map = {
            'MNQ': 'NQ=F',
            'MES': 'ES=F',
            'NQ': 'NQ=F',
            'ES': 'ES=F'
        }
        return symbol_map.get(symbol.upper(), symbol)
    
    def get_data(self, symbol, interval='5m', force_update=False, verbose=True):
        """
        Obtiene datos automáticamente (descarga o actualiza)
        
        Args:
            symbol: Símbolo del futuro (MNQ, MES, NQ, ES)
            interval: Intervalo de tiempo
            force_update: Forzar descarga completa
            verbose: Mostrar mensajes
            
        Returns:
            DataFrame con datos OHLCV
        """
        symbol = symbol.upper()
        yahoo_symbol = self._get_yahoo_symbol(symbol)
        key = self._get_symbol_key(symbol, interval)
        
        # Archivo CSV
        csv_file = self.data_dir / f"{symbol}_{interval}_latest.csv"
        
        # Verificar si necesita actualización
        needs_update = force_update
        if not needs_update and csv_file.exists():
            # Verificar última actualización
            if key in self.metadata:
                last_update = datetime.fromisoformat(self.metadata[key]['last_update'])
                hours_since_update = (datetime.now() - last_update).total_seconds() / 3600
                
                # Actualizar si han pasado más de 1 hora
                needs_update = hours_since_update > 1
                
                if verbose and not needs_update:
                    print(f"✓ Usando datos en caché de {symbol} ({interval})")
                    print(f"  Última actualización: {last_update.strftime('%Y-%m-%d %H:%M')}")
        else:
            needs_update = True
        
        # Descargar o actualizar datos
        if needs_update:
            if verbose:
                print(f"\n{'='*60}")
                print(f"Descargando datos de {symbol} ({interval})...")
                print(f"{'='*60}")
            
            # Calcular fechas (restar días del presente hacia el pasado)
            max_days = self._get_max_period(interval)
            end_date = datetime.now()
            start_date = end_date - timedelta(days=max_days - 1)  # -1 para incluir hoy
            
            if verbose:
                print(f"Período: {start_date.strftime('%Y-%m-%d')} a {end_date.strftime('%Y-%m-%d')}")
                print(f"Máximo disponible: {max_days} días")
            
            try:
                # Descargar datos en bloques si es necesario
                if max_days > 60 and interval in ['1m', '5m', '15m', '30m']:
                    data = self._download_in_chunks(yahoo_symbol, start_date, end_date, interval, verbose)
                else:
                    data = self._download_single(yahoo_symbol, start_date, end_date, interval, verbose)
                
                if data is not None and not data.empty:
                    # Guardar datos
                    data.to_csv(csv_file)
                    
                    # Actualizar metadata
                    self.metadata[key] = {
                        'symbol': symbol,
                        'yahoo_symbol': yahoo_symbol,
                        'interval': interval,
                        'last_update': datetime.now().isoformat(),
                        'start_date': data.index[0].isoformat(),
                        'end_date': data.index[-1].isoformat(),
                        'records': len(data),
                        'file': str(csv_file)
                    }
                    self._save_metadata()
                    
                    if verbose:
                        print(f"✓ Descargados {len(data)} registros")
                        print(f"✓ Guardado en {csv_file}")
                        print(f"  Desde: {data.index[0]}")
                        print(f"  Hasta: {data.index[-1]}")
                    
                    return data
                else:
                    if verbose:
                        print("❌ No se pudieron descargar datos")
                    return None
                    
            except Exception as e:
                if verbose:
                    print(f"❌ Error al descargar: {str(e)}")
                
                # Intentar cargar datos antiguos si existen
                if csv_file.exists():
                    if verbose:
                        print("⚠️ Usando datos antiguos en caché")
                    return pd.read_csv(csv_file, index_col=0, parse_dates=True)
                return None
        else:
            # Cargar datos del caché
            return pd.read_csv(csv_file, index_col=0, parse_dates=True)
    
    def _download_single(self, yahoo_symbol, start_date, end_date, interval, verbose):
        """Descarga datos en una sola petición"""
        ticker = yf.Ticker(yahoo_symbol)
        df = ticker.history(
            start=start_date.strftime('%Y-%m-%d'),
            end=end_date.strftime('%Y-%m-%d'),
            interval=interval
        )
        
        if df.empty:
            return None
        
        # Formatear columnas
        df.columns = df.columns.str.lower()
        df = df.rename(columns={
            'open': 'Open',
            'high': 'High',
            'low': 'Low',
            'close': 'Close',
            'volume': 'Volume'
        })
        
        df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
        df = df.dropna()
        
        # Asegurar que el índice sea DatetimeIndex sin timezone
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
        
        # Remover timezone para compatibilidad con backtesting.py
        if df.index.tz is not None:
            df.index = df.index.tz_localize(None)
        
        return df
    
    def _download_in_chunks(self, yahoo_symbol, start_date, end_date, interval, verbose):
        """Descarga datos en bloques para evitar límites"""
        chunk_days = 30  # Descargar en bloques de 30 días
        all_data = []
        
        current_start = start_date
        while current_start < end_date:
            current_end = min(current_start + timedelta(days=chunk_days), end_date)
            
            if verbose:
                print(f"  Descargando: {current_start.strftime('%Y-%m-%d')} a {current_end.strftime('%Y-%m-%d')}")
            
            chunk = self._download_single(yahoo_symbol, current_start, current_end, interval, False)
            if chunk is not None and not chunk.empty:
                all_data.append(chunk)
            
            current_start = current_end
        
        if all_data:
            combined = pd.concat(all_data)
            combined = combined[~combined.index.duplicated(keep='last')]
            return combined.sort_index()
        
        return None
    
    def update_all(self, symbols=None, intervals=None, verbose=True):
        """
        Actualiza todos los símbolos guardados
        
        Args:
            symbols: Lista de símbolos a actualizar (None = todos)
            intervals: Lista de intervalos a actualizar (None = todos)
        """
        if verbose:
            print("\n" + "="*60)
            print("ACTUALIZACIÓN AUTOMÁTICA DE DATOS")
            print("="*60)
        
        updated = 0
        for key, info in self.metadata.items():
            symbol = info['symbol']
            interval = info['interval']
            
            # Filtrar por símbolos e intervalos si se especifican
            if symbols and symbol not in symbols:
                continue
            if intervals and interval not in intervals:
                continue
            
            if verbose:
                print(f"\nActualizando {symbol} ({interval})...")
            
            data = self.get_data(symbol, interval, force_update=True, verbose=False)
            if data is not None:
                updated += 1
                if verbose:
                    print(f"✓ {symbol} ({interval}): {len(data)} registros")
        
        if verbose:
            print(f"\n✓ Actualizados {updated} conjuntos de datos")
    
    def get_info(self, symbol=None, interval=None):
        """Obtiene información de datos disponibles"""
        print("\n" + "="*60)
        print("DATOS DISPONIBLES")
        print("="*60)
        
        if not self.metadata:
            print("No hay datos descargados aún")
            return
        
        for key, info in self.metadata.items():
            if symbol and info['symbol'] != symbol.upper():
                continue
            if interval and info['interval'] != interval:
                continue
            
            print(f"\n{info['symbol']} - {info['interval']}")
            print(f"  Registros: {info['records']}")
            print(f"  Desde: {info['start_date']}")
            print(f"  Hasta: {info['end_date']}")
            print(f"  Última actualización: {info['last_update']}")
            print(f"  Archivo: {info['file']}")
    
    def clean_old_data(self, days=30):
        """Elimina datos antiguos no actualizados"""
        removed = 0
        cutoff = datetime.now() - timedelta(days=days)
        
        keys_to_remove = []
        for key, info in self.metadata.items():
            last_update = datetime.fromisoformat(info['last_update'])
            if last_update < cutoff:
                # Eliminar archivo
                file_path = Path(info['file'])
                if file_path.exists():
                    file_path.unlink()
                keys_to_remove.append(key)
                removed += 1
        
        for key in keys_to_remove:
            del self.metadata[key]
        
        if removed > 0:
            self._save_metadata()
            print(f"✓ Eliminados {removed} conjuntos de datos antiguos")
        else:
            print("No hay datos antiguos para eliminar")


# Función de conveniencia
def get_latest_data(symbol, interval='5m', verbose=True):
    """
    Función rápida para obtener datos actualizados
    
    Args:
        symbol: MNQ, MES, NQ, ES
        interval: 1m, 5m, 15m, 30m, 1h, 1d
        verbose: Mostrar mensajes
    
    Returns:
        DataFrame con datos OHLCV
    """
    manager = AutoDataManager()
    return manager.get_data(symbol, interval, verbose=verbose)
