"""
Módulo de Rastreamento de Performance
Monitora e analisa resultados de trading
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import json
import matplotlib.pyplot as plt
import seaborn as sns

class PerformanceTracker:
    """
    Rastreador de performance para análise de resultados
    """
    
    def __init__(self):
        self.trades = []
        self.daily_stats = {}
        self.monthly_stats = {}
        self.performance_metrics = {}
        
        # Configurações
        self.risk_free_rate = 0.02  # 2% ao ano
        self.benchmark_return = 0.08  # 8% ao ano (S&P 500)
        
        # Carregar dados salvos se existirem
        self._load_performance_data()
    
    def add_trade(self, trade_data: Dict):
        """
        Adiciona um trade ao histórico
        
        Args:
            trade_data: Dados do trade
        """
        # Adicionar timestamp se não existir
        if 'timestamp' not in trade_data:
            trade_data['timestamp'] = datetime.now()
        
        # Adicionar ao histórico
        self.trades.append(trade_data)
        
        # Atualizar estatísticas
        self._update_statistics()
        
        # Salvar dados
        self._save_performance_data()
    
    def _update_statistics(self):
        """Atualiza todas as estatísticas"""
        if not self.trades:
            return
        
        # Converter para DataFrame para facilitar análise
        df = pd.DataFrame(self.trades)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)
        
        # Estatísticas diárias
        self._update_daily_stats(df)
        
        # Estatísticas mensais
        self._update_monthly_stats(df)
        
        # Métricas de performance
        self._update_performance_metrics(df)
    
    def _update_daily_stats(self, df: pd.DataFrame):
        """Atualiza estatísticas diárias"""
        daily_groups = df.groupby(df.index.date)
        
        for date, group in daily_groups:
            date_str = date.isoformat()
            
            self.daily_stats[date_str] = {
                'trades_count': len(group),
                'winning_trades': len(group[group['profit'] > 0]),
                'losing_trades': len(group[group['profit'] < 0]),
                'total_profit': group['profit'].sum(),
                'total_volume': group['position_size'].sum(),
                'win_rate': len(group[group['profit'] > 0]) / len(group) if len(group) > 0 else 0,
                'avg_profit': group['profit'].mean(),
                'max_profit': group['profit'].max(),
                'max_loss': group['profit'].min(),
                'profit_factor': abs(group[group['profit'] > 0]['profit'].sum() / 
                                   group[group['profit'] < 0]['profit'].sum()) if len(group[group['profit'] < 0]) > 0 else float('inf')
            }
    
    def _update_monthly_stats(self, df: pd.DataFrame):
        """Atualiza estatísticas mensais"""
        monthly_groups = df.groupby(df.index.to_period('M'))
        
        for month, group in monthly_groups:
            month_str = str(month)
            
            self.monthly_stats[month_str] = {
                'trades_count': len(group),
                'winning_trades': len(group[group['profit'] > 0]),
                'losing_trades': len(group[group['profit'] < 0]),
                'total_profit': group['profit'].sum(),
                'total_volume': group['position_size'].sum(),
                'win_rate': len(group[group['profit'] > 0]) / len(group) if len(group) > 0 else 0,
                'avg_profit': group['profit'].mean(),
                'profit_factor': abs(group[group['profit'] > 0]['profit'].sum() / 
                                   group[group['profit'] < 0]['profit'].sum()) if len(group[group['profit'] < 0]) > 0 else float('inf'),
                'sharpe_ratio': self._calculate_sharpe_ratio(group['profit']),
                'max_drawdown': self._calculate_max_drawdown(group['profit'])
            }
    
    def _update_performance_metrics(self, df: pd.DataFrame):
        """Atualiza métricas de performance gerais"""
        if df.empty:
            return
        
        # Retornos
        returns = df['profit'] / df['position_size']
        cumulative_returns = (1 + returns).cumprod()
        
        # Métricas básicas
        total_trades = len(df)
        winning_trades = len(df[df['profit'] > 0])
        losing_trades = len(df[df['profit'] < 0])
        
        # Taxa de sucesso
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        # Lucro total
        total_profit = df['profit'].sum()
        total_volume = df['position_size'].sum()
        
        # Profit factor
        gross_profit = df[df['profit'] > 0]['profit'].sum()
        gross_loss = abs(df[df['profit'] < 0]['profit'].sum())
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
        
        # Retorno médio
        avg_return = returns.mean()
        avg_winning_return = returns[returns > 0].mean() if len(returns[returns > 0]) > 0 else 0
        avg_losing_return = returns[returns < 0].mean() if len(returns[returns < 0]) > 0 else 0
        
        # Volatilidade
        volatility = returns.std()
        
        # Sharpe ratio
        sharpe_ratio = self._calculate_sharpe_ratio(returns)
        
        # Sortino ratio
        sortino_ratio = self._calculate_sortino_ratio(returns)
        
        # Maximum drawdown
        max_drawdown = self._calculate_max_drawdown(cumulative_returns)
        
        # Calmar ratio
        calmar_ratio = self._calculate_calmar_ratio(cumulative_returns, max_drawdown)
        
        # Atualizar métricas
        self.performance_metrics = {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'total_profit': total_profit,
            'total_volume': total_volume,
            'profit_factor': profit_factor,
            'avg_return': avg_return,
            'avg_winning_return': avg_winning_return,
            'avg_losing_return': avg_losing_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'max_drawdown': max_drawdown,
            'calmar_ratio': calmar_ratio,
            'cumulative_return': cumulative_returns.iloc[-1] - 1 if len(cumulative_returns) > 0 else 0
        }
    
    def _calculate_sharpe_ratio(self, returns: pd.Series) -> float:
        """Calcula Sharpe Ratio"""
        if len(returns) < 2:
            return 0.0
        
        excess_returns = returns - (self.risk_free_rate / 252)  # Assumindo 252 dias úteis
        return excess_returns.mean() / returns.std() if returns.std() > 0 else 0.0
    
    def _calculate_sortino_ratio(self, returns: pd.Series) -> float:
        """Calcula Sortino Ratio"""
        if len(returns) < 2:
            return 0.0
        
        excess_returns = returns - (self.risk_free_rate / 252)
        downside_returns = returns[returns < 0]
        
        if len(downside_returns) == 0:
            return float('inf')
        
        downside_deviation = downside_returns.std()
        return excess_returns.mean() / downside_deviation if downside_deviation > 0 else 0.0
    
    def _calculate_max_drawdown(self, cumulative_returns: pd.Series) -> float:
        """Calcula Maximum Drawdown"""
        if len(cumulative_returns) < 2:
            return 0.0
        
        running_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - running_max) / running_max
        return abs(drawdown.min())
    
    def _calculate_calmar_ratio(self, cumulative_returns: pd.Series, max_drawdown: float) -> float:
        """Calcula Calmar Ratio"""
        if max_drawdown == 0:
            return 0.0
        
        total_return = cumulative_returns.iloc[-1] - 1 if len(cumulative_returns) > 0 else 0
        return total_return / max_drawdown
    
    def get_summary(self) -> Dict:
        """Retorna resumo da performance"""
        return {
            'overall': self.performance_metrics,
            'recent_days': self._get_recent_days_summary(),
            'monthly_summary': self._get_monthly_summary()
        }
    
    def _get_recent_days_summary(self, days: int = 7) -> Dict:
        """Retorna resumo dos últimos dias"""
        if not self.daily_stats:
            return {}
        
        recent_dates = sorted(self.daily_stats.keys(), reverse=True)[:days]
        recent_stats = {date: self.daily_stats[date] for date in recent_dates}
        
        return recent_stats
    
    def _get_monthly_summary(self) -> Dict:
        """Retorna resumo mensal"""
        return self.monthly_stats
    
    def get_trade_analysis(self) -> Dict:
        """Retorna análise detalhada dos trades"""
        if not self.trades:
            return {}
        
        df = pd.DataFrame(self.trades)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Análise por hora do dia
        df['hour'] = df['timestamp'].dt.hour
        hourly_analysis = df.groupby('hour').agg({
            'profit': ['count', 'sum', 'mean'],
            'position_size': 'sum'
        }).round(4)
        
        # Análise por dia da semana
        df['day_of_week'] = df['timestamp'].dt.day_name()
        daily_analysis = df.groupby('day_of_week').agg({
            'profit': ['count', 'sum', 'mean'],
            'position_size': 'sum'
        }).round(4)
        
        # Análise de sequências
        win_streak, loss_streak = self._analyze_streaks(df)
        
        return {
            'hourly_analysis': hourly_analysis.to_dict(),
            'daily_analysis': daily_analysis.to_dict(),
            'win_streak': win_streak,
            'loss_streak': loss_streak,
            'profit_distribution': self._analyze_profit_distribution(df)
        }
    
    def _analyze_streaks(self, df: pd.DataFrame) -> Tuple[int, int]:
        """Analisa sequências de vitórias e derrotas"""
        if df.empty:
            return 0, 0
        
        # Criar série de resultados (1 para vitória, -1 para derrota)
        results = (df['profit'] > 0).astype(int)
        results = results.replace(0, -1)
        
        # Encontrar sequências
        current_streak = 1
        max_win_streak = 0
        max_loss_streak = 0
        
        for i in range(1, len(results)):
            if results.iloc[i] == results.iloc[i-1]:
                current_streak += 1
            else:
                if results.iloc[i-1] == 1:  # Vitória
                    max_win_streak = max(max_win_streak, current_streak)
                else:  # Derrota
                    max_loss_streak = max(max_loss_streak, current_streak)
                current_streak = 1
        
        # Verificar última sequência
        if results.iloc[-1] == 1:
            max_win_streak = max(max_win_streak, current_streak)
        else:
            max_loss_streak = max(max_loss_streak, current_streak)
        
        return max_win_streak, max_loss_streak
    
    def _analyze_profit_distribution(self, df: pd.DataFrame) -> Dict:
        """Analisa distribuição dos lucros"""
        if df.empty:
            return {}
        
        profits = df['profit']
        
        return {
            'min': profits.min(),
            'max': profits.max(),
            'mean': profits.mean(),
            'median': profits.median(),
            'std': profits.std(),
            'skewness': profits.skew(),
            'kurtosis': profits.kurtosis(),
            'percentiles': {
                '10%': profits.quantile(0.1),
                '25%': profits.quantile(0.25),
                '50%': profits.quantile(0.5),
                '75%': profits.quantile(0.75),
                '90%': profits.quantile(0.9)
            }
        }
    
    def generate_charts(self, save_path: str = "charts/"):
        """Gera gráficos de performance"""
        if not self.trades:
            print("Nenhum trade para gerar gráficos")
            return
        
        # Criar diretório se não existir
        import os
        os.makedirs(save_path, exist_ok=True)
        
        df = pd.DataFrame(self.trades)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)
        
        # 1. Equity Curve
        self._plot_equity_curve(df, save_path)
        
        # 2. Drawdown Chart
        self._plot_drawdown(df, save_path)
        
        # 3. Monthly Returns
        self._plot_monthly_returns(df, save_path)
        
        # 4. Win/Loss Distribution
        self._plot_win_loss_distribution(df, save_path)
        
        print(f"Gráficos salvos em {save_path}")
    
    def _plot_equity_curve(self, df: pd.DataFrame, save_path: str):
        """Plota curva de equity"""
        plt.figure(figsize=(12, 6))
        
        # Calcular equity curve
        cumulative_profit = df['profit'].cumsum()
        
        plt.plot(cumulative_profit.index, cumulative_profit.values, linewidth=2)
        plt.title('Curva de Equity', fontsize=14, fontweight='bold')
        plt.xlabel('Data')
        plt.ylabel('Lucro Acumulado ($)')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        plt.savefig(f"{save_path}/equity_curve.png", dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_drawdown(self, df: pd.DataFrame, save_path: str):
        """Plota gráfico de drawdown"""
        plt.figure(figsize=(12, 6))
        
        # Calcular drawdown
        cumulative_profit = df['profit'].cumsum()
        running_max = cumulative_profit.expanding().max()
        drawdown = (cumulative_profit - running_max) / running_max * 100
        
        plt.fill_between(drawdown.index, drawdown.values, 0, alpha=0.3, color='red')
        plt.plot(drawdown.index, drawdown.values, color='red', linewidth=1)
        plt.title('Drawdown (%)', fontsize=14, fontweight='bold')
        plt.xlabel('Data')
        plt.ylabel('Drawdown (%)')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        plt.savefig(f"{save_path}/drawdown.png", dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_monthly_returns(self, df: pd.DataFrame, save_path: str):
        """Plota retornos mensais"""
        plt.figure(figsize=(12, 6))
        
        # Calcular retornos mensais
        monthly_returns = df['profit'].resample('M').sum()
        
        colors = ['green' if x > 0 else 'red' for x in monthly_returns.values]
        plt.bar(monthly_returns.index, monthly_returns.values, color=colors, alpha=0.7)
        plt.title('Retornos Mensais', fontsize=14, fontweight='bold')
        plt.xlabel('Mês')
        plt.ylabel('Retorno ($)')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        plt.savefig(f"{save_path}/monthly_returns.png", dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_win_loss_distribution(self, df: pd.DataFrame, save_path: str):
        """Plota distribuição de vitórias e derrotas"""
        plt.figure(figsize=(10, 6))
        
        # Separar vitórias e derrotas
        wins = df[df['profit'] > 0]['profit']
        losses = df[df['profit'] < 0]['profit']
        
        plt.hist([wins, losses], bins=20, alpha=0.7, 
                label=['Vitórias', 'Derrotas'], color=['green', 'red'])
        plt.title('Distribuição de Lucros e Perdas', fontsize=14, fontweight='bold')
        plt.xlabel('Lucro/Perda ($)')
        plt.ylabel('Frequência')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        plt.savefig(f"{save_path}/win_loss_distribution.png", dpi=300, bbox_inches='tight')
        plt.close()
    
    def _save_performance_data(self):
        """Salva dados de performance em arquivo"""
        try:
            data = {
                'trades': self.trades,
                'daily_stats': self.daily_stats,
                'monthly_stats': self.monthly_stats,
                'performance_metrics': self.performance_metrics
            }
            
            with open('performance_data.json', 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
        except Exception as e:
            print(f"Erro ao salvar dados de performance: {e}")
    
    def _load_performance_data(self):
        """Carrega dados de performance de arquivo"""
        try:
            with open('performance_data.json', 'r') as f:
                data = json.load(f)
            
            self.trades = data.get('trades', [])
            self.daily_stats = data.get('daily_stats', {})
            self.monthly_stats = data.get('monthly_stats', {})
            self.performance_metrics = data.get('performance_metrics', {})
            
            print("Dados de performance carregados")
            
        except FileNotFoundError:
            print("Arquivo de performance não encontrado")
        except Exception as e:
            print(f"Erro ao carregar dados de performance: {e}")
    
    def update(self):
        """Atualiza estatísticas (chamado periodicamente)"""
        self._update_statistics()
    
    def reset(self):
        """Reseta todos os dados de performance"""
        self.trades = []
        self.daily_stats = {}
        self.monthly_stats = {}
        self.performance_metrics = {}
        
        print("Dados de performance resetados")