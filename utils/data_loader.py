"""
Cargador de datos para futuros desde múltiples fuentes
"""
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
from typing import Optional
import os

def download_futures_data(
    symbol: str,
    start_date: str,
    end_date: str,
    interval: str = '1m',
    save_csv: bool = True
) -> pd.DataFrame:
    """
    Descarga datos de futuros desde Yahoo Finance
    
    Args:
        symbol: Símbolo del futuro (ej: 'NQ=F', 'ES=F')
        start_date: Fecha inicio (YYYY-MM-DD)
        end_date: Fecha fin (YYYY-MM-DD)
        interval: Intervalo (1m, 5m, 15m, 30m, 1h, 1d)
        save_csv: Guardar datos en CSV
    
    Returns:
        DataFrame con OHLCV
    """
    print(f"Descargando {symbol} desde {start_date} hasta {end_date} ({interval})...")
    
    ticker = yf.Ticker(symbol)
    df = ticker.history(start=start_date, end=end_date, interval=interval)
    
    if df.empty:
        raise ValueError(f"No se pudieron descargar datos para {symbol}")
    
    # Renombrar columnas al formato estándar
    df.columns = df.columns.str.lower()
    df = df.rename(columns={
        'open': 'Open',
        'high': 'High',
        'low': 'Low',
        'close': 'Close',
        'volume': 'Volume'
    })
    
    # Eliminar columnas innecesarias
    df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
    
    # Eliminar filas con NaN
    df = df.dropna()
    
    print(f"✓ Descargados {len(df)} registros")
    
    if save_csv:
        os.makedirs('data', exist_ok=True)
        filename = f"data/{symbol.replace('=', '_')}_{interval}_{start_date}_{end_date}.csv"
        df.to_csv(filename)
        print(f"✓ Guardado en {filename}")
    
    return df

def load_csv_data(filepath: str) -> pd.DataFrame:
    """Carga datos desde CSV"""
    df = pd.read_csv(filepath, index_col=0, parse_dates=True)
    
    # Asegurar que tiene las columnas correctas
    required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
    if not all(col in df.columns for col in required_cols):
        raise ValueError(f"CSV debe contener columnas: {required_cols}")
    
    return df[required_cols]

def resample_data(df: pd.DataFrame, timeframe: str) -> pd.DataFrame:
    """
    Resamplea datos a un timeframe diferente
    
    Args:
        df: DataFrame con OHLCV
        timeframe: Nuevo timeframe ('5T', '15T', '30T', '1H', etc.)
    """
    resampled = pd.DataFrame()
    resampled['Open'] = df['Open'].resample(timeframe).first()
    resampled['High'] = df['High'].resample(timeframe).max()
    resampled['Low'] = df['Low'].resample(timeframe).min()
    resampled['Close'] = df['Close'].resample(timeframe).last()
    resampled['Volume'] = df['Volume'].resample(timeframe).sum()
    
    return resampled.dropna()

def get_recent_data(
    symbol: str,
    days: int = 30,
    interval: str = '1m'
) -> pd.DataFrame:
    """Obtiene datos recientes (útil para testing rápido)"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    return download_futures_data(
        symbol=symbol,
        start_date=start_date.strftime('%Y-%m-%d'),
        end_date=end_date.strftime('%Y-%m-%d'),
        interval=interval,
        save_csv=False
    )

def filter_trading_hours(
    df: pd.DataFrame,
    start_hour: int = 8,
    start_minute: int = 30,
    end_hour: int = 15,
    end_minute: int = 0
) -> pd.DataFrame:
    """Filtra datos por horario de trading"""
    df = df.copy()
    df['hour'] = df.index.hour
    df['minute'] = df.index.minute
    
    start_time = start_hour * 60 + start_minute
    end_time = end_hour * 60 + end_minute
    df['time_minutes'] = df['hour'] * 60 + df['minute']
    
    filtered = df[(df['time_minutes'] >= start_time) & (df['time_minutes'] <= end_time)]
    
    return filtered.drop(['hour', 'minute', 'time_minutes'], axis=1)
