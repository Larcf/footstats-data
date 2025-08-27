"""
Módulo de Análise Wyckoff
Implementa o método Wyckoff para análise de fases de mercado
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

@dataclass
class WyckoffPhase:
    """Representa uma fase do método Wyckoff"""
    name: str
    description: str
    characteristics: List[str]
    trading_implications: List[str]

class WyckoffAnalyzer:
    """
    Analisador baseado no método Wyckoff
    Identifica fases de acumulação, markup, distribuição e markdown
    """
    
    def __init__(self):
        self.phases = self._initialize_phases()
        self.current_phase = None
        self.phase_history = []
        self.support_resistance_levels = {}
    
    def _initialize_phases(self) -> Dict[str, WyckoffPhase]:
        """Inicializa as fases do método Wyckoff"""
        return {
            'accumulation': WyckoffPhase(
                name='Accumulation',
                description='Fase de acumulação onde smart money compra ativos',
                characteristics=[
                    'Preço lateraliza em uma faixa estreita',
                    'Volume diminui gradualmente',
                    'Formação de suporte em níveis específicos',
                    'Testes de suporte com volume baixo'
                ],
                trading_implications=[
                    'Preparar para posições longas',
                    'Aguardar confirmação de breakout',
                    'Identificar níveis de entrada'
                ]
            ),
            'markup': WyckoffPhase(
                name='Markup',
                description='Fase de alta com tendência definida',
                characteristics=[
                    'Preço rompe resistência com volume alto',
                    'Pullbacks para testar suporte',
                    'Volume confirma movimentos de alta',
                    'Médias móveis em tendência de alta'
                ],
                trading_implications=[
                    'Manter posições longas',
                    'Adicionar em pullbacks',
                    'Usar stop loss em suportes'
                ]
            ),
            'distribution': WyckoffPhase(
                name='Distribution',
                description='Fase de distribuição onde smart money vende',
                characteristics=[
                    'Preço lateraliza após alta prolongada',
                    'Volume aumenta em quedas',
                    'Formação de resistência',
                    'Testes de resistência com volume alto'
                ],
                trading_implications=[
                    'Considerar sair de posições longas',
                    'Preparar para posições short',
                    'Aguardar confirmação de reversão'
                ]
            ),
            'markdown': WyckoffPhase(
                name='Markdown',
                description='Fase de baixa com tendência definida',
                characteristics=[
                    'Preço rompe suporte com volume alto',
                    'Rallies para testar resistência',
                    'Volume confirma movimentos de baixa',
                    'Médias móveis em tendência de baixa'
                ],
                trading_implications=[
                    'Considerar posições short',
                    'Usar rallies para entrar',
                    'Stop loss em resistências'
                ]
            )
        }
    
    def analyze(self, market_data: pd.DataFrame) -> Dict:
        """
        Analisa dados de mercado usando método Wyckoff
        
        Args:
            market_data: DataFrame com OHLCV
            
        Returns:
            Dict com análise Wyckoff
        """
        if market_data.empty or len(market_data) < 100:
            return self._get_default_analysis()
        
        # Identificar fases
        phase_analysis = self._identify_phases(market_data)
        
        # Identificar níveis de suporte e resistência
        support_resistance = self._identify_support_resistance(market_data)
        
        # Análise de volume
        volume_analysis = self._analyze_volume_patterns(market_data)
        
        # Análise de momentum
        momentum_analysis = self._analyze_momentum(market_data)
        
        # Combinar análises
        combined_analysis = self._combine_wyckoff_analysis(
            phase_analysis, support_resistance, volume_analysis, momentum_analysis
        )
        
        return combined_analysis
    
    def _identify_phases(self, data: pd.DataFrame) -> Dict:
        """Identifica a fase atual do mercado"""
        if len(data) < 50:
            return {'current_phase': 'unknown', 'confidence': 0.0}
        
        # Calcular indicadores técnicos para análise
        sma_20 = data['close'].rolling(20).mean()
        sma_50 = data['close'].rolling(50).mean()
        atr = self._calculate_atr(data)
        
        # Análise de tendência
        current_price = data['close'].iloc[-1]
        current_sma_20 = sma_20.iloc[-1]
        current_sma_50 = sma_50.iloc[-1]
        
        # Análise de volatilidade
        current_atr = atr.iloc[-1]
        atr_sma = atr.rolling(20).mean().iloc[-1]
        
        # Análise de volume
        volume_sma = data['volume'].rolling(20).mean()
        current_volume = data['volume'].iloc[-1]
        current_volume_sma = volume_sma.iloc[-1]
        
        # Identificar fase baseada em características
        phase_scores = {
            'accumulation': 0,
            'markup': 0,
            'distribution': 0,
            'markdown': 0
        }
        
        # Características de Accumulation
        if (abs(current_price - current_sma_20) / current_sma_20 < 0.02 and  # Preço lateral
            current_atr < atr_sma * 0.8 and  # Baixa volatilidade
            current_volume < current_volume_sma * 1.2):  # Volume baixo
            phase_scores['accumulation'] += 3
        
        # Características de Markup
        if (current_price > current_sma_20 > current_sma_50 and  # Tendência de alta
            current_atr > atr_sma * 0.8 and  # Volatilidade normal/alta
            current_volume > current_volume_sma * 0.8):  # Volume confirmando
            phase_scores['markup'] += 3
        
        # Características de Distribution
        if (abs(current_price - current_sma_20) / current_sma_20 < 0.03 and  # Preço lateral
            current_atr > atr_sma * 1.2 and  # Alta volatilidade
            current_volume > current_volume_sma * 1.5):  # Volume alto
            phase_scores['distribution'] += 3
        
        # Características de Markdown
        if (current_price < current_sma_20 < current_sma_50 and  # Tendência de baixa
            current_atr > atr_sma * 0.8 and  # Volatilidade normal/alta
            current_volume > current_volume_sma * 0.8):  # Volume confirmando
            phase_scores['markdown'] += 3
        
        # Análise de padrões de preço
        price_patterns = self._analyze_price_patterns(data)
        for phase, score in price_patterns.items():
            phase_scores[phase] += score
        
        # Determinar fase dominante
        best_phase = max(phase_scores, key=phase_scores.get)
        max_score = phase_scores[best_phase]
        
        # Calcular confiança baseada no score
        confidence = min(max_score / 5.0, 1.0)  # Normalizar para 0-1
        
        return {
            'current_phase': best_phase,
            'confidence': confidence,
            'phase_scores': phase_scores,
            'description': self.phases[best_phase].description if best_phase in self.phases else 'Unknown'
        }
    
    def _analyze_price_patterns(self, data: pd.DataFrame) -> Dict[str, int]:
        """Analisa padrões de preço específicos do Wyckoff"""
        patterns = {'accumulation': 0, 'markup': 0, 'distribution': 0, 'markdown': 0}
        
        if len(data) < 30:
            return patterns
        
        # Análise de suporte e resistência
        highs = data['high'].rolling(10).max()
        lows = data['low'].rolling(10).min()
        
        # Identificar testes de suporte/resistência
        current_high = highs.iloc[-1]
        current_low = lows.iloc[-1]
        current_price = data['close'].iloc[-1]
        
        # Testes de suporte (característica de accumulation)
        if (current_price > current_low * 0.98 and  # Preço próximo ao suporte
            data['volume'].iloc[-1] < data['volume'].rolling(20).mean().iloc[-1] * 0.8):  # Volume baixo
            patterns['accumulation'] += 1
        
        # Testes de resistência (característica de distribution)
        if (current_price < current_high * 1.02 and  # Preço próximo à resistência
            data['volume'].iloc[-1] > data['volume'].rolling(20).mean().iloc[-1] * 1.2):  # Volume alto
            patterns['distribution'] += 1
        
        # Análise de tendência
        price_change_20 = (data['close'].iloc[-1] - data['close'].iloc[-20]) / data['close'].iloc[-20]
        
        if price_change_20 > 0.05:  # Alta de 5% ou mais
            patterns['markup'] += 1
        elif price_change_20 < -0.05:  # Baixa de 5% ou mais
            patterns['markdown'] += 1
        
        return patterns
    
    def _identify_support_resistance(self, data: pd.DataFrame) -> Dict:
        """Identifica níveis de suporte e resistência"""
        if len(data) < 50:
            return {'support': [], 'resistance': [], 'key_levels': []}
        
        # Identificar pivôs (highs e lows)
        highs = data['high'].rolling(5, center=True).max()
        lows = data['low'].rolling(5, center=True).min()
        
        # Encontrar níveis significativos
        support_levels = []
        resistance_levels = []
        
        # Análise de suporte
        for i in range(10, len(data) - 10):
            if (data['low'].iloc[i] == lows.iloc[i] and
                data['low'].iloc[i] < data['low'].iloc[i-1] and
                data['low'].iloc[i] < data['low'].iloc[i+1]):
                
                # Verificar se é um nível significativo
                level = data['low'].iloc[i]
                touches = sum(1 for j in range(len(data)) 
                            if abs(data['low'].iloc[j] - level) / level < 0.01)
                
                if touches >= 2:  # Pelo menos 2 toques
                    support_levels.append({
                        'level': level,
                        'strength': touches,
                        'last_touch': i
                    })
        
        # Análise de resistência
        for i in range(10, len(data) - 10):
            if (data['high'].iloc[i] == highs.iloc[i] and
                data['high'].iloc[i] > data['high'].iloc[i-1] and
                data['high'].iloc[i] > data['high'].iloc[i+1]):
                
                # Verificar se é um nível significativo
                level = data['high'].iloc[i]
                touches = sum(1 for j in range(len(data)) 
                            if abs(data['high'].iloc[j] - level) / level < 0.01)
                
                if touches >= 2:  # Pelo menos 2 toques
                    resistance_levels.append({
                        'level': level,
                        'strength': touches,
                        'last_touch': i
                    })
        
        # Ordenar por força (número de toques)
        support_levels.sort(key=lambda x: x['strength'], reverse=True)
        resistance_levels.sort(key=lambda x: x['strength'], reverse=True)
        
        # Níveis chave (mais fortes)
        key_levels = []
        for level in support_levels[:3] + resistance_levels[:3]:
            key_levels.append({
                'type': 'support' if level in support_levels else 'resistance',
                'level': level['level'],
                'strength': level['strength']
            })
        
        return {
            'support': support_levels[:5],
            'resistance': resistance_levels[:5],
            'key_levels': key_levels
        }
    
    def _analyze_volume_patterns(self, data: pd.DataFrame) -> Dict:
        """Analisa padrões de volume específicos do Wyckoff"""
        if len(data) < 20:
            return {'pattern': 'unknown', 'confirmation': False}
        
        # Volume médio
        volume_sma = data['volume'].rolling(20).mean()
        current_volume = data['volume'].iloc[-1]
        current_volume_sma = volume_sma.iloc[-1]
        
        # Análise de confirmação de volume
        price_change = data['close'].iloc[-1] - data['close'].iloc[-2]
        
        if price_change > 0 and current_volume > current_volume_sma * 1.2:
            pattern = 'bullish_confirmation'
            confirmation = True
        elif price_change < 0 and current_volume > current_volume_sma * 1.2:
            pattern = 'bearish_confirmation'
            confirmation = True
        elif abs(price_change) < 0.001 and current_volume < current_volume_sma * 0.8:
            pattern = 'consolidation'
            confirmation = True
        else:
            pattern = 'divergence'
            confirmation = False
        
        return {
            'pattern': pattern,
            'confirmation': confirmation,
            'volume_ratio': current_volume / current_volume_sma if current_volume_sma > 0 else 1.0
        }
    
    def _analyze_momentum(self, data: pd.DataFrame) -> Dict:
        """Analisa momentum para confirmação de fase"""
        if len(data) < 14:
            return {'strength': 'neutral', 'direction': 'neutral'}
        
        # RSI
        rsi = self._calculate_rsi(data['close'])
        current_rsi = rsi.iloc[-1]
        
        # MACD
        ema_12 = data['close'].ewm(span=12).mean()
        ema_26 = data['close'].ewm(span=26).mean()
        macd = ema_12 - ema_26
        signal = macd.ewm(span=9).mean()
        
        current_macd = macd.iloc[-1]
        current_signal = signal.iloc[-1]
        
        # Análise de momentum
        if current_rsi > 70:
            rsi_signal = 'overbought'
        elif current_rsi < 30:
            rsi_signal = 'oversold'
        else:
            rsi_signal = 'neutral'
        
        if current_macd > current_signal:
            macd_signal = 'bullish'
        else:
            macd_signal = 'bearish'
        
        # Combinar sinais
        if rsi_signal == 'oversold' and macd_signal == 'bullish':
            direction = 'bullish'
            strength = 'strong'
        elif rsi_signal == 'overbought' and macd_signal == 'bearish':
            direction = 'bearish'
            strength = 'strong'
        elif rsi_signal == 'neutral' and macd_signal == 'bullish':
            direction = 'bullish'
            strength = 'weak'
        elif rsi_signal == 'neutral' and macd_signal == 'bearish':
            direction = 'bearish'
            strength = 'weak'
        else:
            direction = 'neutral'
            strength = 'neutral'
        
        return {
            'strength': strength,
            'direction': direction,
            'rsi': rsi_signal,
            'macd': macd_signal
        }
    
    def _combine_wyckoff_analysis(self, phase_analysis, support_resistance, 
                                  volume_analysis, momentum_analysis) -> Dict:
        """Combina todas as análises Wyckoff"""
        current_phase = phase_analysis.get('current_phase', 'unknown')
        confidence = phase_analysis.get('confidence', 0.0)
        
        # Implicações de trading baseadas na fase
        trading_implications = []
        if current_phase in self.phases:
            trading_implications = self.phases[current_phase].trading_implications
        
        # Score de confiança baseado em múltiplos fatores
        confidence_factors = {
            'phase_identification': confidence,
            'volume_confirmation': 1.0 if volume_analysis.get('confirmation') else 0.5,
            'momentum_alignment': 1.0 if momentum_analysis.get('direction') != 'neutral' else 0.5,
            'support_resistance': 1.0 if len(support_resistance.get('key_levels', [])) > 0 else 0.5
        }
        
        overall_confidence = sum(confidence_factors.values()) / len(confidence_factors)
        
        return {
            'phase': current_phase,
            'confidence': overall_confidence,
            'description': phase_analysis.get('description', ''),
            'trading_implications': trading_implications,
            'support_resistance': support_resistance,
            'volume_analysis': volume_analysis,
            'momentum_analysis': momentum_analysis,
            'confidence_factors': confidence_factors
        }
    
    def _calculate_atr(self, data: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calcula Average True Range"""
        high = data['high']
        low = data['low']
        close = data['close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(period).mean()
        
        return atr
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calcula Relative Strength Index"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def _get_default_analysis(self) -> Dict:
        """Retorna análise padrão quando não há dados suficientes"""
        return {
            'phase': 'unknown',
            'confidence': 0.0,
            'description': 'Dados insuficientes para análise',
            'trading_implications': ['Aguardar mais dados'],
            'support_resistance': {'support': [], 'resistance': [], 'key_levels': []},
            'volume_analysis': {'pattern': 'unknown', 'confirmation': False},
            'momentum_analysis': {'strength': 'neutral', 'direction': 'neutral'},
            'confidence_factors': {}
        }