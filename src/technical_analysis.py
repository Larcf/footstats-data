"""
Módulo de Análise Técnica
Implementa indicadores técnicos para análise de mercado
"""

import numpy as np
import pandas as pd
import ta
from typing import Dict, List, Tuple

class TechnicalAnalyzer:
    """
    Analisador técnico com múltiplos indicadores
    """
    
    def __init__(self):
        self.indicators = {}
        self.signals = {}
    
    def analyze(self, market_data: pd.DataFrame) -> Dict:
        """
        Analisa dados de mercado e retorna sinais técnicos
        
        Args:
            market_data: DataFrame com OHLCV
            
        Returns:
            Dict com sinais técnicos
        """
        if market_data.empty:
            return self._get_default_signals()
        
        # Calcular indicadores
        self._calculate_indicators(market_data)
        
        # Gerar sinais
        self._generate_signals(market_data)
        
        # Combinar sinais
        combined_signal = self._combine_signals()
        
        return combined_signal
    
    def _calculate_indicators(self, data: pd.DataFrame):
        """Calcula todos os indicadores técnicos"""
        # Médias móveis
        self.indicators['sma_20'] = ta.trend.sma_indicator(data['close'], window=20)
        self.indicators['sma_50'] = ta.trend.sma_indicator(data['close'], window=50)
        self.indicators['ema_12'] = ta.trend.ema_indicator(data['close'], window=12)
        self.indicators['ema_26'] = ta.trend.ema_indicator(data['close'], window=26)
        
        # RSI
        self.indicators['rsi'] = ta.momentum.rsi(data['close'], window=14)
        
        # MACD
        macd = ta.trend.MACD(data['close'])
        self.indicators['macd'] = macd.macd()
        self.indicators['macd_signal'] = macd.macd_signal()
        self.indicators['macd_histogram'] = macd.macd_diff()
        
        # Bollinger Bands
        bb = ta.volatility.BollingerBands(data['close'])
        self.indicators['bb_upper'] = bb.bollinger_hband()
        self.indicators['bb_middle'] = bb.bollinger_mavg()
        self.indicators['bb_lower'] = bb.bollinger_lband()
        
        # Stochastic
        stoch = ta.momentum.StochasticOscillator(data['high'], data['low'], data['close'])
        self.indicators['stoch_k'] = stoch.stoch()
        self.indicators['stoch_d'] = stoch.stoch_signal()
        
        # ATR (Average True Range)
        self.indicators['atr'] = ta.volatility.average_true_range(data['high'], data['low'], data['close'])
        
        # Volume indicators
        self.indicators['volume_sma'] = ta.volume.volume_sma(data['close'], data['volume'])
        self.indicators['obv'] = ta.volume.on_balance_volume(data['close'], data['volume'])
        
        # Williams %R
        self.indicators['williams_r'] = ta.momentum.williams_r(data['high'], data['low'], data['close'])
        
        # CCI (Commodity Channel Index)
        self.indicators['cci'] = ta.trend.cci(data['high'], data['low'], data['close'])
    
    def _generate_signals(self, data: pd.DataFrame):
        """Gera sinais baseados nos indicadores"""
        signals = {}
        
        # Sinais de tendência
        signals['trend'] = self._analyze_trend(data)
        
        # Sinais de momentum
        signals['momentum'] = self._analyze_momentum(data)
        
        # Sinais de volatilidade
        signals['volatility'] = self._analyze_volatility(data)
        
        # Sinais de volume
        signals['volume'] = self._analyze_volume(data)
        
        # Sinais de reversão
        signals['reversal'] = self._analyze_reversal(data)
        
        self.signals = signals
    
    def _analyze_trend(self, data: pd.DataFrame) -> str:
        """Analisa tendência do mercado"""
        if len(data) < 50:
            return 'neutral'
        
        current_price = data['close'].iloc[-1]
        sma_20 = self.indicators['sma_20'].iloc[-1]
        sma_50 = self.indicators['sma_50'].iloc[-1]
        ema_12 = self.indicators['ema_12'].iloc[-1]
        ema_26 = self.indicators['ema_26'].iloc[-1]
        
        # Condições para tendência de alta
        bullish_conditions = [
            current_price > sma_20,
            sma_20 > sma_50,
            ema_12 > ema_26,
            current_price > ema_12
        ]
        
        # Condições para tendência de baixa
        bearish_conditions = [
            current_price < sma_20,
            sma_20 < sma_50,
            ema_12 < ema_26,
            current_price < ema_12
        ]
        
        bullish_score = sum(bullish_conditions)
        bearish_score = sum(bearish_conditions)
        
        if bullish_score >= 3:
            return 'bullish'
        elif bearish_score >= 3:
            return 'bearish'
        else:
            return 'neutral'
    
    def _analyze_momentum(self, data: pd.DataFrame) -> Dict:
        """Analisa momentum do mercado"""
        if len(data) < 14:
            return {'strength': 'neutral', 'direction': 'neutral'}
        
        rsi = self.indicators['rsi'].iloc[-1]
        macd = self.indicators['macd'].iloc[-1]
        macd_signal = self.indicators['macd_signal'].iloc[-1]
        stoch_k = self.indicators['stoch_k'].iloc[-1]
        williams_r = self.indicators['williams_r'].iloc[-1]
        
        # Análise RSI
        if rsi > 70:
            rsi_signal = 'overbought'
        elif rsi < 30:
            rsi_signal = 'oversold'
        else:
            rsi_signal = 'neutral'
        
        # Análise MACD
        if macd > macd_signal:
            macd_signal = 'bullish'
        else:
            macd_signal = 'bearish'
        
        # Análise Stochastic
        if stoch_k > 80:
            stoch_signal = 'overbought'
        elif stoch_k < 20:
            stoch_signal = 'oversold'
        else:
            stoch_signal = 'neutral'
        
        # Combinar sinais
        bullish_count = sum([
            rsi_signal == 'oversold',
            macd_signal == 'bullish',
            stoch_signal == 'oversold'
        ])
        
        bearish_count = sum([
            rsi_signal == 'overbought',
            macd_signal == 'bearish',
            stoch_signal == 'overbought'
        ])
        
        if bullish_count > bearish_count:
            direction = 'bullish'
            strength = 'strong' if bullish_count >= 2 else 'weak'
        elif bearish_count > bullish_count:
            direction = 'bearish'
            strength = 'strong' if bearish_count >= 2 else 'weak'
        else:
            direction = 'neutral'
            strength = 'neutral'
        
        return {
            'strength': strength,
            'direction': direction,
            'rsi': rsi_signal,
            'macd': macd_signal,
            'stochastic': stoch_signal
        }
    
    def _analyze_volatility(self, data: pd.DataFrame) -> Dict:
        """Analisa volatilidade do mercado"""
        if len(data) < 20:
            return {'level': 'normal', 'trend': 'stable'}
        
        atr = self.indicators['atr'].iloc[-1]
        bb_upper = self.indicators['bb_upper'].iloc[-1]
        bb_lower = self.indicators['bb_lower'].iloc[-1]
        bb_middle = self.indicators['bb_middle'].iloc[-1]
        
        # Calcular largura das Bollinger Bands
        bb_width = (bb_upper - bb_lower) / bb_middle
        
        # Análise ATR
        atr_sma = self.indicators['atr'].rolling(20).mean().iloc[-1]
        
        if atr > atr_sma * 1.5:
            volatility_level = 'high'
        elif atr < atr_sma * 0.5:
            volatility_level = 'low'
        else:
            volatility_level = 'normal'
        
        # Análise Bollinger Bands
        if bb_width > 0.1:  # 10% de largura
            bb_volatility = 'high'
        elif bb_width < 0.05:  # 5% de largura
            bb_volatility = 'low'
        else:
            bb_volatility = 'normal'
        
        # Combinar análises
        if volatility_level == 'high' or bb_volatility == 'high':
            level = 'high'
        elif volatility_level == 'low' or bb_volatility == 'low':
            level = 'low'
        else:
            level = 'normal'
        
        return {
            'level': level,
            'atr': volatility_level,
            'bollinger': bb_volatility,
            'bb_width': bb_width
        }
    
    def _analyze_volume(self, data: pd.DataFrame) -> Dict:
        """Analisa volume do mercado"""
        if len(data) < 20:
            return {'trend': 'neutral', 'confirmation': False}
        
        current_volume = data['volume'].iloc[-1]
        volume_sma = self.indicators['volume_sma'].iloc[-1]
        obv = self.indicators['obv'].iloc[-1]
        
        # Tendência do volume
        if current_volume > volume_sma * 1.2:
            volume_trend = 'increasing'
        elif current_volume < volume_sma * 0.8:
            volume_trend = 'decreasing'
        else:
            volume_trend = 'stable'
        
        # Confirmação de tendência pelo volume
        price_change = data['close'].iloc[-1] - data['close'].iloc[-2]
        volume_confirmation = (price_change > 0 and volume_trend == 'increasing') or \
                             (price_change < 0 and volume_trend == 'decreasing')
        
        return {
            'trend': volume_trend,
            'confirmation': volume_confirmation,
            'ratio': current_volume / volume_sma if volume_sma > 0 else 1.0
        }
    
    def _analyze_reversal(self, data: pd.DataFrame) -> Dict:
        """Analisa possíveis reversões"""
        if len(data) < 20:
            return {'probability': 'low', 'signals': []}
        
        reversal_signals = []
        
        # Divergência RSI
        if self._check_rsi_divergence(data):
            reversal_signals.append('rsi_divergence')
        
        # Padrões de candlestick
        if self._check_candlestick_patterns(data):
            reversal_signals.append('candlestick_pattern')
        
        # Suporte/Resistência
        if self._check_support_resistance(data):
            reversal_signals.append('support_resistance')
        
        # Probabilidade baseada no número de sinais
        if len(reversal_signals) >= 2:
            probability = 'high'
        elif len(reversal_signals) == 1:
            probability = 'medium'
        else:
            probability = 'low'
        
        return {
            'probability': probability,
            'signals': reversal_signals
        }
    
    def _check_rsi_divergence(self, data: pd.DataFrame) -> bool:
        """Verifica divergência RSI"""
        if len(data) < 20:
            return False
        
        # Implementar lógica de divergência
        # Simplificado para exemplo
        return False
    
    def _check_candlestick_patterns(self, data: pd.DataFrame) -> bool:
        """Verifica padrões de candlestick"""
        if len(data) < 3:
            return False
        
        # Implementar padrões de reversão
        # Simplificado para exemplo
        return False
    
    def _check_support_resistance(self, data: pd.DataFrame) -> bool:
        """Verifica níveis de suporte/resistência"""
        if len(data) < 20:
            return False
        
        # Implementar análise de suporte/resistência
        # Simplificado para exemplo
        return False
    
    def _combine_signals(self) -> Dict:
        """Combina todos os sinais em uma decisão final"""
        trend = self.signals.get('trend', 'neutral')
        momentum = self.signals.get('momentum', {})
        volatility = self.signals.get('volatility', {})
        volume = self.signals.get('volume', {})
        reversal = self.signals.get('reversal', {})
        
        # Score combinado
        score = 0
        
        # Tendência (peso: 30%)
        if trend == 'bullish':
            score += 30
        elif trend == 'bearish':
            score -= 30
        
        # Momentum (peso: 25%)
        if momentum.get('direction') == 'bullish':
            score += 25
        elif momentum.get('direction') == 'bearish':
            score -= 25
        
        # Volume (peso: 20%)
        if volume.get('confirmation'):
            score += 20
        
        # Volatilidade (peso: 15%)
        if volatility.get('level') == 'normal':
            score += 15
        
        # Reversão (peso: 10%)
        if reversal.get('probability') == 'low':
            score += 10
        
        # Decisão final
        if score > 20:
            action = 'buy'
            confidence = min(score / 100, 1.0)
        elif score < -20:
            action = 'sell'
            confidence = min(abs(score) / 100, 1.0)
        else:
            action = 'hold'
            confidence = 0.0
        
        return {
            'action': action,
            'confidence': confidence,
            'score': score,
            'trend': trend,
            'momentum': momentum,
            'volatility': volatility,
            'volume': volume,
            'reversal': reversal
        }
    
    def _get_default_signals(self) -> Dict:
        """Retorna sinais padrão quando não há dados"""
        return {
            'action': 'hold',
            'confidence': 0.0,
            'score': 0,
            'trend': 'neutral',
            'momentum': {'strength': 'neutral', 'direction': 'neutral'},
            'volatility': {'level': 'normal', 'trend': 'stable'},
            'volume': {'trend': 'neutral', 'confirmation': False},
            'reversal': {'probability': 'low', 'signals': []}
        }