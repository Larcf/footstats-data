"""
Módulo de Gestão de Risco
Controla exposição, perdas e estratégias de proteção
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import json

class RiskManager:
    """
    Gerenciador de risco para trading
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.risk_config = config.get('risk', {})
        
        # Estado do risco
        self.daily_loss = 0.0
        self.total_loss = 0.0
        self.max_drawdown = 0.0
        self.peak_balance = 0.0
        self.current_balance = 0.0
        
        # Histórico de trades
        self.trade_history = []
        self.daily_stats = {}
        
        # Configurações de risco
        self.max_daily_loss = self.risk_config.get('max_daily_loss', 500)
        self.max_position_size = self.risk_config.get('max_position_size', 0.1)
        self.correlation_threshold = self.risk_config.get('correlation_threshold', 0.7)
        self.max_drawdown_limit = self.risk_config.get('max_drawdown_limit', 0.2)
        
        # Reset diário
        self.last_reset_date = datetime.now().date()
    
    def check_risk(self) -> bool:
        """
        Verifica se é seguro fazer um trade
        
        Returns:
            bool: True se seguro, False se arriscado
        """
        # Reset diário se necessário
        self._check_daily_reset()
        
        # Verificar perda diária
        if self.daily_loss >= self.max_daily_loss:
            return False
        
        # Verificar drawdown
        if self.max_drawdown >= self.max_drawdown_limit:
            return False
        
        # Verificar correlação com posições existentes
        if self._check_correlation_risk():
            return False
        
        # Verificar volatilidade do mercado
        if self._check_volatility_risk():
            return False
        
        return True
    
    def _check_daily_reset(self):
        """Reseta estatísticas diárias se necessário"""
        current_date = datetime.now().date()
        
        if current_date > self.last_reset_date:
            # Salvar estatísticas do dia anterior
            self._save_daily_stats()
            
            # Resetar estatísticas diárias
            self.daily_loss = 0.0
            self.last_reset_date = current_date
            
            print(f"Reset diário realizado - {current_date}")
    
    def _save_daily_stats(self):
        """Salva estatísticas do dia"""
        if self.last_reset_date not in self.daily_stats:
            self.daily_stats[self.last_reset_date.isoformat()] = {
                'daily_loss': self.daily_loss,
                'total_loss': self.total_loss,
                'max_drawdown': self.max_drawdown,
                'trades_count': len([t for t in self.trade_history 
                                   if t['date'].date() == self.last_reset_date])
            }
    
    def _check_correlation_risk(self) -> bool:
        """Verifica risco de correlação entre posições"""
        if not self.trade_history:
            return False
        
        # Implementar verificação de correlação
        # Por enquanto, retorna False (sem risco)
        return False
    
    def _check_volatility_risk(self) -> bool:
        """Verifica risco de volatilidade"""
        if not self.trade_history:
            return False
        
        # Calcular volatilidade recente
        recent_trades = [t for t in self.trade_history 
                        if t['date'] > datetime.now() - timedelta(hours=24)]
        
        if len(recent_trades) < 5:
            return False
        
        # Calcular volatilidade dos retornos
        returns = [t['return'] for t in recent_trades if 'return' in t]
        if returns:
            volatility = np.std(returns)
            
            # Se volatilidade for muito alta, bloquear trades
            if volatility > 0.1:  # 10% de volatilidade
                return True
        
        return False
    
    def calculate_position_size(self, base_amount: float, confidence: float) -> float:
        """
        Calcula tamanho da posição baseado na confiança e risco
        
        Args:
            base_amount: Valor base do investimento
            confidence: Confiança da análise (0-1)
            
        Returns:
            float: Tamanho da posição ajustado
        """
        # Ajustar baseado na confiança
        confidence_multiplier = 0.5 + (confidence * 0.5)  # 0.5 a 1.0
        
        # Ajustar baseado no risco atual
        risk_multiplier = self._calculate_risk_multiplier()
        
        # Calcular posição final
        position_size = base_amount * confidence_multiplier * risk_multiplier
        
        # Aplicar limite máximo
        max_position = self.current_balance * self.max_position_size
        position_size = min(position_size, max_position)
        
        return position_size
    
    def _calculate_risk_multiplier(self) -> float:
        """Calcula multiplicador baseado no risco atual"""
        # Baseado na perda diária
        daily_loss_ratio = self.daily_loss / self.max_daily_loss
        
        # Baseado no drawdown
        drawdown_ratio = self.max_drawdown / self.max_drawdown_limit
        
        # Escolher o pior cenário
        risk_ratio = max(daily_loss_ratio, drawdown_ratio)
        
        # Multiplicador diminui conforme risco aumenta
        if risk_ratio < 0.3:
            return 1.0
        elif risk_ratio < 0.6:
            return 0.7
        elif risk_ratio < 0.8:
            return 0.5
        else:
            return 0.3
    
    def update_trade_result(self, trade_id: str, profit: float, 
                           position_size: float, confidence: float):
        """
        Atualiza estatísticas após resultado do trade
        
        Args:
            trade_id: ID do trade
            profit: Lucro/Prejuízo do trade
            position_size: Tamanho da posição
            confidence: Confiança da análise
        """
        # Atualizar balanço
        self.current_balance += profit
        
        # Atualizar perdas
        if profit < 0:
            self.daily_loss += abs(profit)
            self.total_loss += abs(profit)
        
        # Atualizar drawdown
        if self.current_balance > self.peak_balance:
            self.peak_balance = self.current_balance
        
        current_drawdown = (self.peak_balance - self.current_balance) / self.peak_balance
        if current_drawdown > self.max_drawdown:
            self.max_drawdown = current_drawdown
        
        # Adicionar ao histórico
        trade_record = {
            'id': trade_id,
            'date': datetime.now(),
            'profit': profit,
            'position_size': position_size,
            'confidence': confidence,
            'daily_loss': self.daily_loss,
            'total_loss': self.total_loss,
            'drawdown': current_drawdown
        }
        
        self.trade_history.append(trade_record)
        
        # Limpar histórico antigo (manter apenas 1000 trades)
        if len(self.trade_history) > 1000:
            self.trade_history = self.trade_history[-1000:]
    
    def should_use_martingale(self, consecutive_losses: int, 
                             current_martingale_level: int) -> bool:
        """
        Decide se deve usar martingale
        
        Args:
            consecutive_losses: Número de perdas consecutivas
            current_martingale_level: Nível atual do martingale
            
        Returns:
            bool: True se deve usar martingale
        """
        # Verificar limite máximo de martingale
        max_martingale = self.config.get('trading', {}).get('max_martingale', 3)
        if current_martingale_level >= max_martingale:
            return False
        
        # Verificar perda diária
        if self.daily_loss >= self.max_daily_loss * 0.8:
            return False
        
        # Verificar drawdown
        if self.max_drawdown >= self.max_drawdown_limit * 0.8:
            return False
        
        # Verificar perdas consecutivas
        if consecutive_losses > 3:
            return False
        
        # Verificar se o mercado ainda é favorável
        if not self._is_market_favorable():
            return False
        
        return True
    
    def _is_market_favorable(self) -> bool:
        """Verifica se o mercado ainda é favorável para martingale"""
        if not self.trade_history:
            return True
        
        # Analisar últimos trades
        recent_trades = [t for t in self.trade_history 
                        if t['date'] > datetime.now() - timedelta(hours=2)]
        
        if len(recent_trades) < 3:
            return True
        
        # Calcular taxa de sucesso recente
        successful_trades = sum(1 for t in recent_trades if t['profit'] > 0)
        success_rate = successful_trades / len(recent_trades)
        
        # Se taxa de sucesso for muito baixa, não usar martingale
        if success_rate < 0.3:
            return False
        
        return True
    
    def calculate_martingale_amount(self, base_amount: float, 
                                  martingale_level: int) -> float:
        """
        Calcula valor para martingale
        
        Args:
            base_amount: Valor base
            martingale_level: Nível do martingale
            
        Returns:
            float: Valor para martingale
        """
        # Estratégia de martingale modificada
        if martingale_level == 1:
            multiplier = 2.0
        elif martingale_level == 2:
            multiplier = 3.0
        elif martingale_level == 3:
            multiplier = 5.0
        else:
            multiplier = 8.0
        
        # Aplicar limite de risco
        max_risk_amount = self.current_balance * 0.2  # Máximo 20% do balanço
        martingale_amount = base_amount * multiplier
        
        return min(martingale_amount, max_risk_amount)
    
    def get_risk_summary(self) -> Dict:
        """Retorna resumo do risco atual"""
        return {
            'daily_loss': self.daily_loss,
            'max_daily_loss': self.max_daily_loss,
            'total_loss': self.total_loss,
            'max_drawdown': self.max_drawdown,
            'max_drawdown_limit': self.max_drawdown_limit,
            'current_balance': self.current_balance,
            'peak_balance': self.peak_balance,
            'risk_level': self._calculate_risk_level(),
            'trades_today': len([t for t in self.trade_history 
                               if t['date'].date() == datetime.now().date()]),
            'total_trades': len(self.trade_history)
        }
    
    def _calculate_risk_level(self) -> str:
        """Calcula nível de risco atual"""
        daily_loss_ratio = self.daily_loss / self.max_daily_loss
        drawdown_ratio = self.max_drawdown / self.max_drawdown_limit
        
        max_ratio = max(daily_loss_ratio, drawdown_ratio)
        
        if max_ratio < 0.3:
            return 'low'
        elif max_ratio < 0.6:
            return 'medium'
        elif max_ratio < 0.8:
            return 'high'
        else:
            return 'critical'
    
    def get_trade_recommendations(self) -> List[str]:
        """Retorna recomendações baseadas no risco atual"""
        recommendations = []
        risk_summary = self.get_risk_summary()
        
        if risk_summary['risk_level'] == 'critical':
            recommendations.append("PARAR TRADING - Risco crítico atingido")
            recommendations.append("Reduzir posições existentes")
            recommendations.append("Revisar estratégia de trading")
        
        elif risk_summary['risk_level'] == 'high':
            recommendations.append("Reduzir tamanho das posições")
            recommendations.append("Evitar martingale")
            recommendations.append("Focar em trades de alta confiança")
        
        elif risk_summary['risk_level'] == 'medium':
            recommendations.append("Manter tamanho normal de posições")
            recommendations.append("Usar martingale com cautela")
            recommendations.append("Monitorar perdas diárias")
        
        else:  # low
            recommendations.append("Tamanho normal de posições")
            recommendations.append("Martingale disponível")
            recommendations.append("Considerar aumentar exposição")
        
        return recommendations
    
    def save_risk_data(self, filename: str = "risk_data.json"):
        """Salva dados de risco em arquivo"""
        try:
            data = {
                'daily_stats': self.daily_stats,
                'trade_history': [
                    {
                        'id': t['id'],
                        'date': t['date'].isoformat(),
                        'profit': t['profit'],
                        'position_size': t['position_size'],
                        'confidence': t['confidence']
                    }
                    for t in self.trade_history
                ],
                'current_state': {
                    'daily_loss': self.daily_loss,
                    'total_loss': self.total_loss,
                    'max_drawdown': self.max_drawdown,
                    'peak_balance': self.peak_balance,
                    'current_balance': self.current_balance
                }
            }
            
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            print(f"Dados de risco salvos em {filename}")
            
        except Exception as e:
            print(f"Erro ao salvar dados de risco: {e}")
    
    def load_risk_data(self, filename: str = "risk_data.json"):
        """Carrega dados de risco de arquivo"""
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            # Carregar estatísticas diárias
            self.daily_stats = data.get('daily_stats', {})
            
            # Carregar histórico de trades
            self.trade_history = []
            for t in data.get('trade_history', []):
                trade_record = {
                    'id': t['id'],
                    'date': datetime.fromisoformat(t['date']),
                    'profit': t['profit'],
                    'position_size': t['position_size'],
                    'confidence': t['confidence']
                }
                self.trade_history.append(trade_record)
            
            # Carregar estado atual
            current_state = data.get('current_state', {})
            self.daily_loss = current_state.get('daily_loss', 0.0)
            self.total_loss = current_state.get('total_loss', 0.0)
            self.max_drawdown = current_state.get('max_drawdown', 0.0)
            self.peak_balance = current_state.get('peak_balance', 0.0)
            self.current_balance = current_state.get('current_balance', 0.0)
            
            print(f"Dados de risco carregados de {filename}")
            
        except FileNotFoundError:
            print(f"Arquivo {filename} não encontrado")
        except Exception as e:
            print(f"Erro ao carregar dados de risco: {e}")