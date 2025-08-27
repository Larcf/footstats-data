"""
Módulo de Interface com Broker
Executa trades e gerencia posições
"""

import requests
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import uuid

class BrokerInterface:
    """
    Interface para execução de trades com broker
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.broker_config = config.get('broker', {})
        
        # Configurações da API
        self.api_key = self.broker_config.get('api_key', '')
        self.api_secret = self.broker_config.get('api_secret', '')
        self.base_url = self.broker_config.get('base_url', 'https://api.broker.com')
        self.demo = self.broker_config.get('demo', True)
        
        # Estado das posições
        self.open_positions = {}
        self.position_history = []
        
        # Headers para requisições
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        # Simular dados se em modo demo
        if self.demo:
            self._initialize_demo_data()
    
    def _initialize_demo_data(self):
        """Inicializa dados de demonstração"""
        self.demo_balance = 10000.0
        self.demo_positions = {}
        self.demo_trade_id = 1000
    
    def place_trade(self, action: str, amount: float, symbol: str, 
                   expiry: int = 5) -> Dict:
        """
        Executa um trade
        
        Args:
            action: 'buy' ou 'sell'
            amount: Valor do investimento
            symbol: Símbolo do ativo
            expiry: Tempo de expiração em minutos
            
        Returns:
            Dict com resultado do trade
        """
        try:
            if self.demo:
                return self._place_demo_trade(action, amount, symbol, expiry)
            else:
                return self._place_real_trade(action, amount, symbol, expiry)
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'trade_id': None
            }
    
    def _place_demo_trade(self, action: str, amount: float, 
                          symbol: str, expiry: int) -> Dict:
        """Executa trade de demonstração"""
        # Verificar saldo
        if amount > self.demo_balance:
            return {
                'success': False,
                'error': 'Saldo insuficiente',
                'trade_id': None
            }
        
        # Gerar ID único para o trade
        trade_id = f"demo_{self.demo_trade_id}"
        self.demo_trade_id += 1
        
        # Simular execução
        time.sleep(0.1)  # Simular latência
        
        # Criar posição
        position = {
            'id': trade_id,
            'action': action,
            'symbol': symbol,
            'amount': amount,
            'entry_price': self._get_current_price(symbol),
            'entry_time': datetime.now(),
            'expiry_time': datetime.now() + timedelta(minutes=expiry),
            'status': 'open'
        }
        
        # Adicionar à lista de posições abertas
        self.demo_positions[trade_id] = position
        
        # Deduzir do saldo
        self.demo_balance -= amount
        
        return {
            'success': True,
            'trade_id': trade_id,
            'entry_price': position['entry_price'],
            'message': f'Demo trade executado: {action} {symbol} - ${amount}'
        }
    
    def _place_real_trade(self, action: str, amount: float, 
                          symbol: str, expiry: int) -> Dict:
        """Executa trade real com o broker"""
        try:
            # Preparar dados do trade
            trade_data = {
                'action': action,
                'amount': amount,
                'symbol': symbol,
                'expiry': expiry,
                'timestamp': int(time.time() * 1000)
            }
            
            # Fazer requisição para o broker
            url = f"{self.base_url}/v1/trade"
            response = requests.post(url, headers=self.headers, json=trade_data)
            
            if response.status_code == 200:
                result = response.json()
                return {
                    'success': True,
                    'trade_id': result.get('trade_id'),
                    'entry_price': result.get('entry_price'),
                    'message': 'Trade executado com sucesso'
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro do broker: {response.status_code}',
                    'trade_id': None
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na execução: {str(e)}',
                'trade_id': None
            }
    
    def get_position_status(self, trade_id: str) -> Dict:
        """
        Obtém status de uma posição
        
        Args:
            trade_id: ID do trade
            
        Returns:
            Dict com status da posição
        """
        try:
            if self.demo:
                return self._get_demo_position_status(trade_id)
            else:
                return self._get_real_position_status(trade_id)
                
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'profit': 0.0
            }
    
    def _get_demo_position_status(self, trade_id: str) -> Dict:
        """Obtém status de posição de demonstração"""
        if trade_id not in self.demo_positions:
            return {
                'status': 'not_found',
                'profit': 0.0
            }
        
        position = self.demo_positions[trade_id]
        
        # Verificar se expirou
        if datetime.now() >= position['expiry_time']:
            # Calcular resultado
            exit_price = self._get_current_price(position['symbol'])
            profit = self._calculate_profit(
                position['action'], 
                position['entry_price'], 
                exit_price, 
                position['amount']
            )
            
            # Marcar como fechada
            position['status'] = 'closed'
            position['exit_price'] = exit_price
            position['exit_time'] = datetime.now()
            position['profit'] = profit
            
            # Adicionar ao histórico
            self.position_history.append(position)
            
            # Remover das posições abertas
            del self.demo_positions[trade_id]
            
            return {
                'status': 'closed',
                'profit': profit,
                'exit_price': exit_price
            }
        
        return {
            'status': 'open',
            'profit': 0.0
        }
    
    def _get_real_position_status(self, trade_id: str) -> Dict:
        """Obtém status de posição real"""
        try:
            url = f"{self.base_url}/v1/position/{trade_id}"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                result = response.json()
                return {
                    'status': result.get('status', 'unknown'),
                    'profit': result.get('profit', 0.0),
                    'exit_price': result.get('exit_price')
                }
            else:
                return {
                    'status': 'error',
                    'error': f'Erro ao obter status: {response.status_code}',
                    'profit': 0.0
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'profit': 0.0
            }
    
    def close_position(self, trade_id: str) -> Dict:
        """
        Fecha uma posição manualmente
        
        Args:
            trade_id: ID do trade
            
        Returns:
            Dict com resultado do fechamento
        """
        try:
            if self.demo:
                return self._close_demo_position(trade_id)
            else:
                return self._close_real_position(trade_id)
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _close_demo_position(self, trade_id: str) -> Dict:
        """Fecha posição de demonstração"""
        if trade_id not in self.demo_positions:
            return {
                'success': False,
                'error': 'Posição não encontrada'
            }
        
        position = self.demo_positions[trade_id]
        
        # Calcular resultado
        exit_price = self._get_current_price(position['symbol'])
        profit = self._calculate_profit(
            position['action'], 
            position['entry_price'], 
            exit_price, 
            position['amount']
        )
        
        # Marcar como fechada
        position['status'] = 'closed'
        position['exit_price'] = exit_price
        position['exit_time'] = datetime.now()
        position['profit'] = profit
        
        # Adicionar ao histórico
        self.position_history.append(position)
        
        # Remover das posições abertas
        del self.demo_positions[trade_id]
        
        # Adicionar ao saldo
        self.demo_balance += position['amount'] + profit
        
        return {
            'success': True,
            'profit': profit,
            'message': 'Posição fechada com sucesso'
        }
    
    def _close_real_position(self, trade_id: str) -> Dict:
        """Fecha posição real"""
        try:
            url = f"{self.base_url}/v1/position/{trade_id}/close"
            response = requests.post(url, headers=self.headers)
            
            if response.status_code == 200:
                result = response.json()
                return {
                    'success': True,
                    'profit': result.get('profit', 0.0),
                    'message': 'Posição fechada com sucesso'
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro ao fechar posição: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _calculate_profit(self, action: str, entry_price: float, 
                          exit_price: float, amount: float) -> float:
        """Calcula lucro/prejuízo de uma posição"""
        if action == 'buy':
            # Posição comprada: lucra se preço sobe
            if exit_price > entry_price:
                return amount * 0.8  # 80% de retorno (exemplo)
            else:
                return -amount  # Perde o investimento
        else:
            # Posição vendida: lucra se preço desce
            if exit_price < entry_price:
                return amount * 0.8  # 80% de retorno (exemplo)
            else:
                return -amount  # Perde o investimento
    
    def _get_current_price(self, symbol: str) -> float:
        """Obtém preço atual de um símbolo (simulado)"""
        # Preços base para simulação
        base_prices = {
            'EUR/USD': 1.0850,
            'GBP/USD': 1.2650,
            'USD/JPY': 148.50,
            'USD/CHF': 0.9050,
            'AUD/USD': 0.6550,
            'USD/CAD': 1.3550
        }
        
        base_price = base_prices.get(symbol, 100.0)
        
        # Adicionar variação aleatória
        import random
        variation = random.uniform(-0.001, 0.001)  # ±0.1%
        
        return base_price * (1 + variation)
    
    def get_account_balance(self) -> Dict:
        """Obtém saldo da conta"""
        if self.demo:
            return {
                'balance': self.demo_balance,
                'currency': 'USD',
                'demo': True
            }
        else:
            try:
                url = f"{self.base_url}/v1/account/balance"
                response = requests.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    result = response.json()
                    return {
                        'balance': result.get('balance', 0.0),
                        'currency': result.get('currency', 'USD'),
                        'demo': False
                    }
                else:
                    return {
                        'balance': 0.0,
                        'currency': 'USD',
                        'error': f'Erro ao obter saldo: {response.status_code}'
                    }
                    
            except Exception as e:
                return {
                    'balance': 0.0,
                    'currency': 'USD',
                    'error': str(e)
                }
    
    def get_open_positions(self) -> List[Dict]:
        """Obtém lista de posições abertas"""
        if self.demo:
            return list(self.demo_positions.values())
        else:
            try:
                url = f"{self.base_url}/v1/positions/open"
                response = requests.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    return response.json().get('positions', [])
                else:
                    return []
                    
            except Exception as e:
                print(f"Erro ao obter posições abertas: {e}")
                return []
    
    def get_position_history(self, limit: int = 100) -> List[Dict]:
        """Obtém histórico de posições"""
        if self.demo:
            return self.position_history[-limit:] if self.position_history else []
        else:
            try:
                url = f"{self.base_url}/v1/positions/history"
                params = {'limit': limit}
                response = requests.get(url, headers=self.headers, params=params)
                
                if response.status_code == 200:
                    return response.json().get('positions', [])
                else:
                    return []
                    
            except Exception as e:
                print(f"Erro ao obter histórico: {e}")
                return []
    
    def get_symbols(self) -> List[str]:
        """Obtém lista de símbolos disponíveis"""
        if self.demo:
            return ['EUR/USD', 'GBP/USD', 'USD/JPY', 'USD/CHF', 'AUD/USD', 'USD/CAD']
        else:
            try:
                url = f"{self.base_url}/v1/symbols"
                response = requests.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    result = response.json()
                    return result.get('symbols', [])
                else:
                    return []
                    
            except Exception as e:
                print(f"Erro ao obter símbolos: {e}")
                return []
    
    def get_symbol_info(self, symbol: str) -> Dict:
        """Obtém informações de um símbolo"""
        if self.demo:
            # Informações simuladas
            return {
                'symbol': symbol,
                'type': 'forex',
                'min_amount': 10.0,
                'max_amount': 10000.0,
                'pip_value': 0.0001,
                'spread': 0.0002
            }
        else:
            try:
                url = f"{self.base_url}/v1/symbols/{symbol}"
                response = requests.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    return response.json()
                else:
                    return {}
                    
            except Exception as e:
                print(f"Erro ao obter informações do símbolo: {e}")
                return {}
    
    def test_connection(self) -> bool:
        """Testa conexão com o broker"""
        try:
            if self.demo:
                return True
            
            url = f"{self.base_url}/v1/ping"
            response = requests.get(url, headers=self.headers, timeout=10)
            
            return response.status_code == 200
            
        except Exception as e:
            print(f"Erro no teste de conexão: {e}")
            return False
    
    def get_trading_hours(self) -> Dict:
        """Obtém horários de trading"""
        if self.demo:
            return {
                'forex': '24/5',
                'stocks': '9:30-16:00 EST',
                'crypto': '24/7'
            }
        else:
            try:
                url = f"{self.base_url}/v1/trading/hours"
                response = requests.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    return response.json()
                else:
                    return {}
                    
            except Exception as e:
                print(f"Erro ao obter horários: {e}")
                return {}
    
    def is_market_open(self, symbol: str) -> bool:
        """Verifica se o mercado está aberto"""
        try:
            if self.demo:
                # Simular mercado sempre aberto para forex
                return True
            
            url = f"{self.base_url}/v1/market/status/{symbol}"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                result = response.json()
                return result.get('open', False)
            else:
                return False
                
        except Exception as e:
            print(f"Erro ao verificar status do mercado: {e}")
            return False