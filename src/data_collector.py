"""
Módulo de Coleta de Dados de Mercado
Coleta dados OHLCV de diferentes fontes
"""

import pandas as pd
import numpy as np
import requests
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json
import os

class DataCollector:
    """
    Coletor de dados de mercado para opções binárias
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.broker_config = config.get('broker', {})
        self.trading_config = config.get('trading', {})
        
        # Configurações de dados
        self.symbols = self.trading_config.get('symbols', ['EUR/USD'])
        self.timeframe = self.trading_config.get('timeframe', '5m')
        self.data_cache = {}
        self.last_update = {}
        
        # Intervalos de atualização
        self.update_intervals = {
            '1m': 60,
            '5m': 300,
            '15m': 900,
            '1h': 3600,
            '4h': 14400,
            '1d': 86400
        }
        
        # Inicializar cache
        for symbol in self.symbols:
            self.data_cache[symbol] = pd.DataFrame()
            self.last_update[symbol] = datetime.min
    
    def get_market_data(self, symbol: Optional[str] = None, 
                       timeframe: Optional[str] = None,
                       limit: int = 1000) -> pd.DataFrame:
        """
        Obtém dados de mercado para análise
        
        Args:
            symbol: Símbolo do ativo (se None, usa o primeiro da lista)
            timeframe: Timeframe dos dados (se None, usa o configurado)
            limit: Número máximo de candles
            
        Returns:
            DataFrame com dados OHLCV
        """
        if symbol is None:
            symbol = self.symbols[0]
        
        if timeframe is None:
            timeframe = self.timeframe
        
        # Verificar se precisa atualizar dados
        if self._should_update_data(symbol, timeframe):
            self._update_market_data(symbol, timeframe, limit)
        
        # Retornar dados do cache
        if symbol in self.data_cache:
            return self.data_cache[symbol].tail(limit)
        
        return pd.DataFrame()
    
    def _should_update_data(self, symbol: str, timeframe: str) -> bool:
        """Verifica se os dados precisam ser atualizados"""
        if symbol not in self.last_update:
            return True
        
        last_update = self.last_update[symbol]
        current_time = datetime.now()
        
        # Calcular intervalo de atualização
        update_interval = self.update_intervals.get(timeframe, 300)  # padrão 5 min
        
        # Verificar se passou tempo suficiente
        time_since_update = (current_time - last_update).total_seconds()
        
        return time_since_update >= update_interval
    
    def _update_market_data(self, symbol: str, timeframe: str, limit: int):
        """Atualiza dados de mercado"""
        try:
            # Tentar diferentes métodos de coleta
            data = None
            
            # Método 1: API do broker (se configurado)
            if self.broker_config.get('api_key'):
                data = self._collect_from_broker(symbol, timeframe, limit)
            
            # Método 2: Dados simulados (para desenvolvimento)
            if data is None or data.empty:
                data = self._generate_simulated_data(symbol, timeframe, limit)
            
            # Atualizar cache
            if data is not None and not data.empty:
                self.data_cache[symbol] = data
                self.last_update[symbol] = datetime.now()
                
                print(f"Dados atualizados para {symbol} - {timeframe}")
            
        except Exception as e:
            print(f"Erro ao atualizar dados para {symbol}: {e}")
    
    def _collect_from_broker(self, symbol: str, timeframe: str, limit: int) -> Optional[pd.DataFrame]:
        """Coleta dados da API do broker"""
        try:
            # Implementar coleta real da API do broker
            # Por enquanto, retorna None para usar dados simulados
            
            # Exemplo de implementação:
            # api_key = self.broker_config.get('api_key')
            # api_secret = self.broker_config.get('api_secret')
            # 
            # headers = {
            #     'Authorization': f'Bearer {api_key}',
            #     'Content-Type': 'application/json'
            # }
            # 
            # url = f"https://api.broker.com/v1/candles/{symbol}/{timeframe}"
            # params = {'limit': limit}
            # 
            # response = requests.get(url, headers=headers, params=params)
            # 
            # if response.status_code == 200:
            #     data = response.json()
            #     return self._parse_broker_data(data)
            
            return None
            
        except Exception as e:
            print(f"Erro na coleta do broker: {e}")
            return None
    
    def _parse_broker_data(self, raw_data: List) -> pd.DataFrame:
        """Converte dados brutos do broker para DataFrame"""
        try:
            # Estrutura esperada: [timestamp, open, high, low, close, volume]
            df = pd.DataFrame(raw_data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            
            # Converter timestamp
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            # Converter para float
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Remover linhas com valores NaN
            df.dropna(inplace=True)
            
            return df
            
        except Exception as e:
            print(f"Erro ao processar dados do broker: {e}")
            return pd.DataFrame()
    
    def _generate_simulated_data(self, symbol: str, timeframe: str, limit: int) -> pd.DataFrame:
        """Gera dados simulados para desenvolvimento"""
        try:
            # Parâmetros base para simulação
            base_price = self._get_base_price(symbol)
            volatility = self._get_volatility(symbol)
            
            # Calcular número de períodos baseado no timeframe
            periods_per_day = self._get_periods_per_day(timeframe)
            total_periods = min(limit, periods_per_day * 30)  # Máximo 30 dias
            
            # Gerar timestamps
            end_time = datetime.now()
            start_time = end_time - timedelta(days=total_periods / periods_per_day)
            
            timestamps = pd.date_range(start=start_time, end=end_time, 
                                     periods=total_periods, freq=timeframe)
            
            # Gerar preços simulados
            prices = self._generate_price_series(base_price, volatility, total_periods)
            
            # Criar DataFrame
            data = pd.DataFrame({
                'timestamp': timestamps,
                'open': prices,
                'high': prices * (1 + np.random.uniform(0, 0.002, total_periods)),
                'low': prices * (1 - np.random.uniform(0, 0.002, total_periods)),
                'close': prices,
                'volume': np.random.uniform(1000, 10000, total_periods)
            })
            
            # Ajustar high/low para serem consistentes
            data['high'] = np.maximum(data['high'], data['open'])
            data['high'] = np.maximum(data['high'], data['close'])
            data['low'] = np.minimum(data['low'], data['open'])
            data['low'] = np.minimum(data['low'], data['close'])
            
            # Definir timestamp como índice
            data.set_index('timestamp', inplace=True)
            
            return data
            
        except Exception as e:
            print(f"Erro ao gerar dados simulados: {e}")
            return pd.DataFrame()
    
    def _get_base_price(self, symbol: str) -> float:
        """Retorna preço base para simulação"""
        base_prices = {
            'EUR/USD': 1.0850,
            'GBP/USD': 1.2650,
            'USD/JPY': 148.50,
            'USD/CHF': 0.9050,
            'AUD/USD': 0.6550,
            'USD/CAD': 1.3550
        }
        
        return base_prices.get(symbol, 100.0)
    
    def _get_volatility(self, symbol: str) -> float:
        """Retorna volatilidade base para simulação"""
        volatilities = {
            'EUR/USD': 0.0008,
            'GBP/USD': 0.0012,
            'USD/JPY': 0.0080,
            'USD/CHF': 0.0007,
            'AUD/USD': 0.0010,
            'USD/CAD': 0.0009
        }
        
        return volatilities.get(symbol, 0.001)
    
    def _get_periods_per_day(self, timeframe: str) -> int:
        """Calcula número de períodos por dia"""
        periods = {
            '1m': 1440,
            '5m': 288,
            '15m': 96,
            '1h': 24,
            '4h': 6,
            '1d': 1
        }
        
        return periods.get(timeframe, 288)  # padrão 5m
    
    def _generate_price_series(self, base_price: float, volatility: float, 
                              periods: int) -> np.ndarray:
        """Gera série de preços simulada"""
        # Usar random walk com tendência
        np.random.seed(int(time.time()) % 10000)  # Seed baseado no tempo
        
        # Retornos aleatórios
        returns = np.random.normal(0, volatility, periods)
        
        # Adicionar tendência leve
        trend = np.linspace(0, 0.0001, periods)  # Tendência de 0.01% por período
        returns += trend
        
        # Calcular preços
        prices = [base_price]
        for ret in returns[1:]:
            new_price = prices[-1] * (1 + ret)
            prices.append(new_price)
        
        return np.array(prices)
    
    def get_multiple_symbols_data(self, symbols: Optional[List[str]] = None, 
                                 timeframe: Optional[str] = None,
                                 limit: int = 1000) -> Dict[str, pd.DataFrame]:
        """
        Obtém dados para múltiplos símbolos
        
        Args:
            symbols: Lista de símbolos (se None, usa todos configurados)
            timeframe: Timeframe dos dados
            limit: Número máximo de candles
            
        Returns:
            Dict com DataFrame para cada símbolo
        """
        if symbols is None:
            symbols = self.symbols
        
        data = {}
        for symbol in symbols:
            data[symbol] = self.get_market_data(symbol, timeframe, limit)
        
        return data
    
    def get_latest_price(self, symbol: str) -> Optional[float]:
        """
        Obtém o preço mais recente de um símbolo
        
        Args:
            symbol: Símbolo do ativo
            
        Returns:
            Preço mais recente ou None se não disponível
        """
        data = self.get_market_data(symbol, limit=1)
        
        if not data.empty:
            return data['close'].iloc[-1]
        
        return None
    
    def get_price_change(self, symbol: str, periods: int = 1) -> Optional[float]:
        """
        Calcula mudança percentual no preço
        
        Args:
            symbol: Símbolo do ativo
            periods: Número de períodos para calcular mudança
            
        Returns:
            Mudança percentual ou None se não disponível
        """
        data = self.get_market_data(symbol, limit=periods + 1)
        
        if len(data) >= periods + 1:
            current_price = data['close'].iloc[-1]
            previous_price = data['close'].iloc[-periods - 1]
            
            return (current_price - previous_price) / previous_price
        
        return None
    
    def get_technical_indicators(self, symbol: str, 
                                indicators: List[str] = None) -> Dict:
        """
        Calcula indicadores técnicos para um símbolo
        
        Args:
            symbol: Símbolo do ativo
            indicators: Lista de indicadores a calcular
            
        Returns:
            Dict com valores dos indicadores
        """
        if indicators is None:
            indicators = ['sma_20', 'rsi', 'macd']
        
        data = self.get_market_data(symbol, limit=100)
        
        if data.empty:
            return {}
        
        result = {}
        
        for indicator in indicators:
            try:
                if indicator == 'sma_20':
                    result[indicator] = data['close'].rolling(20).mean().iloc[-1]
                elif indicator == 'rsi':
                    result[indicator] = self._calculate_rsi(data['close'])
                elif indicator == 'macd':
                    result[indicator] = self._calculate_macd(data['close'])
                # Adicionar mais indicadores conforme necessário
                
            except Exception as e:
                print(f"Erro ao calcular {indicator}: {e}")
                result[indicator] = None
        
        return result
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> float:
        """Calcula RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi.iloc[-1] if not rsi.empty else 50.0
    
    def _calculate_macd(self, prices: pd.Series) -> Dict:
        """Calcula MACD"""
        ema_12 = prices.ewm(span=12).mean()
        ema_26 = prices.ewm(span=26).mean()
        macd_line = ema_12 - ema_26
        signal_line = macd_line.ewm(span=9).mean()
        
        return {
            'macd': macd_line.iloc[-1] if not macd_line.empty else 0.0,
            'signal': signal_line.iloc[-1] if not signal_line.empty else 0.0,
            'histogram': (macd_line - signal_line).iloc[-1] if not macd_line.empty else 0.0
        }
    
    def save_data_to_file(self, symbol: str, filename: str = None):
        """Salva dados em arquivo CSV"""
        if filename is None:
            filename = f"{symbol}_{self.timeframe}_{datetime.now().strftime('%Y%m%d')}.csv"
        
        data = self.get_market_data(symbol)
        
        if not data.empty:
            data.to_csv(filename)
            print(f"Dados salvos em {filename}")
        else:
            print("Nenhum dado para salvar")
    
    def load_data_from_file(self, filename: str, symbol: str = None) -> pd.DataFrame:
        """Carrega dados de arquivo CSV"""
        try:
            data = pd.read_csv(filename, index_col=0, parse_dates=True)
            
            if symbol:
                self.data_cache[symbol] = data
                self.last_update[symbol] = datetime.now()
            
            return data
            
        except Exception as e:
            print(f"Erro ao carregar dados de {filename}: {e}")
            return pd.DataFrame()
    
    def get_data_summary(self) -> Dict:
        """Retorna resumo dos dados coletados"""
        summary = {}
        
        for symbol in self.symbols:
            data = self.data_cache.get(symbol, pd.DataFrame())
            
            if not data.empty:
                summary[symbol] = {
                    'rows': len(data),
                    'columns': list(data.columns),
                    'date_range': f"{data.index[0]} to {data.index[-1]}",
                    'last_update': self.last_update.get(symbol, 'Never'),
                    'latest_price': data['close'].iloc[-1] if 'close' in data.columns else None
                }
            else:
                summary[symbol] = {
                    'rows': 0,
                    'columns': [],
                    'date_range': 'No data',
                    'last_update': 'Never',
                    'latest_price': None
                }
        
        return summary