#!/usr/bin/env python3
"""
Robô de Trading para Opções Binárias
Combina Análise Técnica + Método Wyckoff + Machine Learning
"""

import os
import time
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from dotenv import load_dotenv

from src.technical_analysis import TechnicalAnalyzer
from src.wyckoff_analyzer import WyckoffAnalyzer
from src.ml_predictor import MLPredictor
from src.risk_manager import RiskManager
from src.broker_interface import BrokerInterface
from src.data_collector import DataCollector
from src.performance_tracker import PerformanceTracker

# Carregar variáveis de ambiente
load_dotenv()

class BinaryOptionsBot:
    """
    Robô principal de trading para opções binárias
    """
    
    def __init__(self, config_file: str = "config.json"):
        self.config = self._load_config(config_file)
        self.setup_logging()
        
        # Inicializar componentes
        self.data_collector = DataCollector(self.config)
        self.technical_analyzer = TechnicalAnalyzer()
        self.wyckoff_analyzer = WyckoffAnalyzer()
        self.ml_predictor = MLPredictor()
        self.risk_manager = RiskManager(self.config)
        self.broker_interface = BrokerInterface(self.config)
        self.performance_tracker = PerformanceTracker()
        
        # Estado do robô
        self.is_running = False
        self.current_position = None
        self.martingale_level = 0
        self.total_profit = 0.0
        
        self.logger.info("Robô de Trading inicializado com sucesso!")
    
    def _load_config(self, config_file: str) -> Dict:
        """Carrega configuração do robô"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Configuração padrão
            default_config = {
                "broker": {
                    "api_key": os.getenv("BROKER_API_KEY", ""),
                    "api_secret": os.getenv("BROKER_API_SECRET", ""),
                    "demo": True
                },
                "trading": {
                    "symbols": ["EUR/USD", "GBP/USD", "USD/JPY"],
                    "timeframe": "5m",
                    "investment_amount": 100,
                    "max_martingale": 3,
                    "profit_target": 0.02,
                    "stop_loss": 0.01
                },
                "risk": {
                    "max_daily_loss": 500,
                    "max_position_size": 0.1,
                    "correlation_threshold": 0.7
                },
                "ml": {
                    "retrain_interval": 24,  # horas
                    "confidence_threshold": 0.7,
                    "use_ensemble": True
                }
            }
            
            # Salvar configuração padrão
            with open(config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
            
            return default_config
    
    def setup_logging(self):
        """Configura sistema de logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('trading_bot.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def start(self):
        """Inicia o robô de trading"""
        self.logger.info("Iniciando robô de trading...")
        self.is_running = True
        
        try:
            while self.is_running:
                self._trading_cycle()
                time.sleep(self.config["trading"].get("cycle_interval", 30))
                
        except KeyboardInterrupt:
            self.logger.info("Robô interrompido pelo usuário")
        except Exception as e:
            self.logger.error(f"Erro no ciclo de trading: {e}")
        finally:
            self.stop()
    
    def stop(self):
        """Para o robô de trading"""
        self.logger.info("Parando robô de trading...")
        self.is_running = False
        self._close_all_positions()
    
    def _trading_cycle(self):
        """Ciclo principal de trading"""
        try:
            # 1. Coletar dados de mercado
            market_data = self.data_collector.get_market_data()
            
            # 2. Análise técnica
            technical_signals = self.technical_analyzer.analyze(market_data)
            
            # 3. Análise Wyckoff
            wyckoff_signals = self.wyckoff_analyzer.analyze(market_data)
            
            # 4. Predição ML
            ml_predictions = self.ml_predictor.predict(market_data)
            
            # 5. Tomar decisão de trading
            trading_decision = self._make_trading_decision(
                technical_signals, wyckoff_signals, ml_predictions
            )
            
            # 6. Executar trades se necessário
            if trading_decision:
                self._execute_trade(trading_decision)
            
            # 7. Gerenciar posições abertas
            self._manage_open_positions()
            
            # 8. Atualizar performance
            self.performance_tracker.update()
            
            # 9. Retreinar modelo ML se necessário
            self._check_ml_retraining()
            
        except Exception as e:
            self.logger.error(f"Erro no ciclo de trading: {e}")
    
    def _make_trading_decision(self, technical_signals, wyckoff_signals, ml_predictions):
        """Combina todos os sinais para tomar decisão de trading"""
        # Score combinado (0-100)
        combined_score = 0
        
        # Peso para cada tipo de análise
        weights = {
            'technical': 0.3,
            'wyckoff': 0.4,
            'ml': 0.3
        }
        
        # Análise técnica
        if technical_signals['trend'] == 'bullish':
            combined_score += 30 * weights['technical']
        elif technical_signals['trend'] == 'bearish':
            combined_score -= 30 * weights['technical']
        
        # Análise Wyckoff
        if wyckoff_signals['phase'] in ['accumulation', 'markup']:
            combined_score += 40 * weights['wyckoff']
        elif wyckoff_signals['phase'] in ['distribution', 'markdown']:
            combined_score -= 40 * weights['wyckoff']
        
        # ML
        if ml_predictions['confidence'] > self.config['ml']['confidence_threshold']:
            if ml_predictions['direction'] == 'up':
                combined_score += 30 * weights['ml']
            else:
                combined_score -= 30 * weights['ml']
        
        # Decisão baseada no score
        if combined_score > 20:
            return {
                'action': 'buy',
                'confidence': combined_score / 100,
                'reason': f"Score combinado: {combined_score:.1f}"
            }
        elif combined_score < -20:
            return {
                'action': 'sell',
                'confidence': abs(combined_score) / 100,
                'reason': f"Score combinado: {combined_score:.1f}"
            }
        
        return None
    
    def _execute_trade(self, decision):
        """Executa trade baseado na decisão"""
        try:
            # Verificar se já há posição aberta
            if self.current_position:
                self.logger.info("Posição já aberta, aguardando fechamento")
                return
            
            # Verificar risco
            if not self.risk_manager.check_risk():
                self.logger.warning("Trade bloqueado por gestão de risco")
                return
            
            # Calcular valor do investimento
            investment = self._calculate_investment_amount()
            
            # Executar trade
            trade_result = self.broker_interface.place_trade(
                action=decision['action'],
                amount=investment,
                symbol=self.config['trading']['symbols'][0],
                expiry=5  # 5 minutos
            )
            
            if trade_result['success']:
                self.current_position = {
                    'id': trade_result['trade_id'],
                    'action': decision['action'],
                    'amount': investment,
                    'entry_time': datetime.now(),
                    'confidence': decision['confidence']
                }
                self.martingale_level = 0
                
                self.logger.info(f"Trade executado: {decision['action']} - {investment} - {decision['reason']}")
            else:
                self.logger.error(f"Falha ao executar trade: {trade_result['error']}")
                
        except Exception as e:
            self.logger.error(f"Erro ao executar trade: {e}")
    
    def _calculate_investment_amount(self):
        """Calcula valor do investimento considerando martingale"""
        base_amount = self.config['trading']['investment_amount']
        
        if self.martingale_level > 0:
            # Martingale: dobra o valor a cada nível
            multiplier = 2 ** self.martingale_level
            return base_amount * multiplier
        
        return base_amount
    
    def _manage_open_positions(self):
        """Gerencia posições abertas"""
        if not self.current_position:
            return
        
        try:
            # Verificar status da posição
            position_status = self.broker_interface.get_position_status(
                self.current_position['id']
            )
            
            if position_status['status'] == 'closed':
                # Posição fechada
                profit = position_status['profit']
                self.total_profit += profit
                
                if profit > 0:
                    self.logger.info(f"Trade lucrativo: +{profit}")
                    self.martingale_level = 0  # Reset martingale
                else:
                    self.logger.info(f"Trade perdedor: {profit}")
                    # Considerar martingale
                    if self._should_use_martingale():
                        self.martingale_level += 1
                        self.logger.info(f"Ativando martingale nível {self.martingale_level}")
                    else:
                        self.logger.info("Martingale não recomendado")
                
                # Limpar posição atual
                self.current_position = None
                
        except Exception as e:
            self.logger.error(f"Erro ao gerenciar posição: {e}")
    
    def _should_use_martingale(self):
        """Decide se deve usar martingale baseado em análise"""
        # Verificar se não excedeu limite máximo
        if self.martingale_level >= self.config['trading']['max_martingale']:
            return False
        
        # Verificar perda diária
        if self.total_profit < -self.config['risk']['max_daily_loss']:
            return False
        
        # Verificar se o mercado ainda é favorável
        # (implementar lógica adicional aqui)
        
        return True
    
    def _close_all_positions(self):
        """Fecha todas as posições abertas"""
        if self.current_position:
            try:
                self.broker_interface.close_position(self.current_position['id'])
                self.logger.info("Todas as posições fechadas")
            except Exception as e:
                self.logger.error(f"Erro ao fechar posições: {e}")
    
    def _check_ml_retraining(self):
        """Verifica se deve retreinar modelo ML"""
        last_retrain = self.ml_predictor.get_last_retrain_time()
        hours_since_retrain = (datetime.now() - last_retrain).total_seconds() / 3600
        
        if hours_since_retrain >= self.config['ml']['retrain_interval']:
            self.logger.info("Iniciando retreinamento do modelo ML...")
            self.ml_predictor.retrain()
    
    def get_status(self):
        """Retorna status atual do robô"""
        return {
            'is_running': self.is_running,
            'current_position': self.current_position,
            'martingale_level': self.martingale_level,
            'total_profit': self.total_profit,
            'performance': self.performance_tracker.get_summary()
        }

if __name__ == "__main__":
    bot = BinaryOptionsBot()
    bot.start()