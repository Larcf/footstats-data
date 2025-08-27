#!/usr/bin/env python3
"""
Testes básicos para o Robô de Trading
"""

import unittest
import sys
import os

# Adicionar diretório pai ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from binary_options_bot import BinaryOptionsBot

class TestBinaryOptionsBot(unittest.TestCase):
    """Testes para a classe principal do robô"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        self.bot = BinaryOptionsBot()
    
    def test_initialization(self):
        """Testa se o robô inicializa corretamente"""
        self.assertIsNotNone(self.bot)
        self.assertIsNotNone(self.bot.config)
        self.assertFalse(self.bot.is_running)
    
    def test_config_loading(self):
        """Testa se as configurações são carregadas corretamente"""
        config = self.bot.config
        
        # Verificar se as seções principais existem
        self.assertIn('broker', config)
        self.assertIn('trading', config)
        self.assertIn('risk', config)
        self.assertIn('ml', config)
        
        # Verificar valores específicos
        self.assertIn('symbols', config['trading'])
        self.assertIn('investment_amount', config['trading'])
        self.assertIn('max_martingale', config['trading'])
    
    def test_status_method(self):
        """Testa o método get_status"""
        status = self.bot.get_status()
        
        # Verificar se retorna um dicionário
        self.assertIsInstance(status, dict)
        
        # Verificar se contém as chaves esperadas
        expected_keys = ['is_running', 'current_position', 'martingale_level', 'total_profit', 'performance']
        for key in expected_keys:
            self.assertIn(key, status)
    
    def test_components_initialization(self):
        """Testa se todos os componentes são inicializados"""
        # Verificar se os componentes principais existem
        self.assertIsNotNone(self.bot.data_collector)
        self.assertIsNotNone(self.bot.technical_analyzer)
        self.assertIsNotNone(self.bot.wyckoff_analyzer)
        self.assertIsNotNone(self.bot.ml_predictor)
        self.assertIsNotNone(self.bot.risk_manager)
        self.assertIsNotNone(self.bot.broker_interface)
        self.assertIsNotNone(self.bot.performance_tracker)

class TestRiskManager(unittest.TestCase):
    """Testes para o gerenciador de risco"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        from src.risk_manager import RiskManager
        config = {
            'risk': {
                'max_daily_loss': 500,
                'max_position_size': 0.1,
                'max_drawdown_limit': 0.2
            },
            'trading': {
                'max_martingale': 3
            }
        }
        self.risk_manager = RiskManager(config)
    
    def test_risk_check(self):
        """Testa a verificação de risco"""
        # Inicialmente deve ser seguro
        self.assertTrue(self.risk_manager.check_risk())
    
    def test_risk_summary(self):
        """Testa o resumo de risco"""
        summary = self.risk_manager.get_risk_summary()
        
        self.assertIsInstance(summary, dict)
        self.assertIn('risk_level', summary)
        self.assertIn('daily_loss', summary)
        self.assertIn('max_drawdown', summary)

class TestDataCollector(unittest.TestCase):
    """Testes para o coletor de dados"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        from src.data_collector import DataCollector
        config = {
            'broker': {},
            'trading': {
                'symbols': ['EUR/USD'],
                'timeframe': '5m'
            }
        }
        self.data_collector = DataCollector(config)
    
    def test_market_data_generation(self):
        """Testa a geração de dados de mercado simulados"""
        data = self.data_collector.get_market_data()
        
        # Verificar se retorna um DataFrame
        import pandas as pd
        self.assertIsInstance(data, pd.DataFrame)
        
        # Verificar se tem as colunas esperadas
        expected_columns = ['open', 'high', 'low', 'close', 'volume']
        for col in expected_columns:
            self.assertIn(col, data.columns)

if __name__ == '__main__':
    # Executar testes
    unittest.main(verbosity=2)