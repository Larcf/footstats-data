# 🤖 Robô de Trading para Opções Binárias

Um robô avançado de trading que combina **Análise Técnica**, **Método Wyckoff** e **Machine Learning** para operar opções binárias com estratégia de martingale inteligente.

## ✨ Características Principais

### 🔬 Análise Multi-Estratégia
- **Análise Técnica**: RSI, MACD, Bollinger Bands, Stochastic, ATR
- **Método Wyckoff**: Identificação de fases de mercado (Accumulation, Markup, Distribution, Markdown)
- **Machine Learning**: Ensemble de modelos (Random Forest, Gradient Boosting, Neural Networks)

### 🧠 Aprendizado Automático
- **Auto-aprendizado**: Modelos se retreinam automaticamente a cada 24h
- **Ensemble Voting**: Combina predições de múltiplos algoritmos
- **Feature Engineering**: 50+ indicadores técnicos como features

### 🎯 Gestão de Risco Inteligente
- **Martingale Adaptativo**: Decide quando usar baseado em análise de mercado
- **Stop Loss Dinâmico**: Ajusta limites baseado na volatilidade
- **Correlação de Ativos**: Evita exposição excessiva em ativos correlacionados

### 📊 Monitoramento Avançado
- **Performance Tracking**: Métricas Sharpe, Sortino, Calmar, Drawdown
- **Análise Temporal**: Performance por hora/dia da semana
- **Gráficos Automáticos**: Equity curve, drawdown, distribuição de lucros

## 🚀 Instalação

### 1. Clonar o Repositório
```bash
git clone <repository-url>
cd binary-options-bot
```

### 2. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 3. Configurar Variáveis de Ambiente
```bash
cp .env.example .env
# Editar .env com suas credenciais
```

### 4. Configurar Broker
Editar `config.json` com suas configurações:
```json
{
  "broker": {
    "api_key": "SUA_API_KEY",
    "api_secret": "SUA_API_SECRET",
    "demo": false
  }
}
```

## 📋 Configuração

### Configurações de Trading
```json
{
  "trading": {
    "symbols": ["EUR/USD", "GBP/USD", "USD/JPY"],
    "timeframe": "5m",
    "investment_amount": 100,
    "max_martingale": 3
  }
}
```

### Configurações de Risco
```json
{
  "risk": {
    "max_daily_loss": 500,
    "max_position_size": 0.1,
    "max_drawdown_limit": 0.2
  }
}
```

### Configurações de ML
```json
{
  "ml": {
    "retrain_interval": 24,
    "confidence_threshold": 0.7,
    "use_ensemble": true
  }
}
```

## 🎮 Como Usar

### 1. Executar o Robô
```bash
python binary_options_bot.py
```

### 2. Modo Demo (Recomendado para Iniciantes)
```json
{
  "broker": {
    "demo": true
  }
}
```

### 3. Modo Real
```json
{
  "broker": {
    "demo": false,
    "api_key": "SUA_CHAVE",
    "api_secret": "SEU_SECRETO"
  }
}
```

## 🔧 Arquitetura do Sistema

### Módulos Principais

#### 1. **BinaryOptionsBot** (`binary_options_bot.py`)
- **Coordenador principal** do robô
- **Orquestra** todos os componentes
- **Gerencia** ciclo de trading

#### 2. **TechnicalAnalyzer** (`src/technical_analysis.py`)
- **Indicadores técnicos**: RSI, MACD, Bollinger Bands
- **Análise de tendência** e momentum
- **Sinais de reversão** e confirmação

#### 3. **WyckoffAnalyzer** (`src/wyckoff_analyzer.py`)
- **Identificação de fases** de mercado
- **Suporte e resistência** dinâmicos
- **Padrões de volume** específicos

#### 4. **MLPredictor** (`src/ml_predictor.py`)
- **Ensemble de modelos** de ML
- **Feature engineering** automático
- **Retreinamento** periódico

#### 5. **RiskManager** (`src/risk_manager.py`)
- **Gestão de posição** dinâmica
- **Estratégia de martingale** inteligente
- **Controle de drawdown** e perdas

#### 6. **DataCollector** (`src/data_collector.py`)
- **Coleta de dados** em tempo real
- **Cache inteligente** de dados
- **Dados simulados** para desenvolvimento

#### 7. **PerformanceTracker** (`src/performance_tracker.py`)
- **Métricas de performance** avançadas
- **Análise temporal** de resultados
- **Geração automática** de gráficos

#### 8. **BrokerInterface** (`src/broker_interface.py`)
- **Interface universal** para brokers
- **Modo demo** integrado
- **Gestão de posições** em tempo real

## 📈 Estratégia de Trading

### 1. **Análise Combinada**
```
Score Final = (Análise Técnica × 0.3) + (Wyckoff × 0.4) + (ML × 0.3)
```

### 2. **Decisão de Trading**
- **Score > 20**: Compra (BUY)
- **Score < -20**: Venda (SELL)
- **Score entre -20 e 20**: Aguardar (HOLD)

### 3. **Estratégia de Martingale**
- **Nível 1**: 2x o valor base
- **Nível 2**: 3x o valor base
- **Nível 3**: 5x o valor base
- **Máximo**: 3 níveis

### 4. **Gestão de Risco**
- **Perda diária máxima**: $500
- **Drawdown máximo**: 20%
- **Tamanho de posição**: 10% do capital

## 🧪 Testes e Validação

### 1. **Backtesting**
```python
# Em desenvolvimento
bot.backtest(start_date="2024-01-01", end_date="2024-12-31")
```

### 2. **Paper Trading**
```json
{
  "broker": {
    "demo": true
  }
}
```

### 3. **Simulação de Mercado**
- **Dados simulados** para desenvolvimento
- **Padrões realistas** de preço
- **Volatilidade** configurável

## 📊 Monitoramento e Análise

### 1. **Dashboard em Tempo Real**
```python
status = bot.get_status()
print(f"Posição atual: {status['current_position']}")
print(f"Lucro total: ${status['total_profit']}")
print(f"Nível martingale: {status['martingale_level']}")
```

### 2. **Relatórios de Performance**
```python
performance = bot.performance_tracker.get_summary()
print(f"Taxa de sucesso: {performance['overall']['win_rate']:.2%}")
print(f"Sharpe Ratio: {performance['overall']['sharpe_ratio']:.2f}")
```

### 3. **Gráficos Automáticos**
```python
bot.performance_tracker.generate_charts("charts/")
# Gera: equity_curve.png, drawdown.png, monthly_returns.png
```

## ⚠️ Avisos Importantes

### 🚨 **Riscos de Trading**
- **Opções binárias** são instrumentos de alto risco
- **Martingale** pode aumentar perdas rapidamente
- **Teste sempre** em modo demo primeiro

### 🔒 **Segurança**
- **Nunca compartilhe** suas chaves de API
- **Use sempre** HTTPS para conexões
- **Monitore** todas as transações

### 📚 **Educação**
- **Entenda** a estratégia antes de usar
- **Estude** análise técnica e Wyckoff
- **Comece pequeno** e aumente gradualmente

## 🛠️ Personalização

### 1. **Adicionar Novos Indicadores**
```python
# Em src/technical_analysis.py
def _calculate_custom_indicator(self, data):
    # Seu indicador personalizado
    pass
```

### 2. **Modificar Estratégia de Martingale**
```python
# Em src/risk_manager.py
def calculate_martingale_amount(self, base_amount, level):
    # Sua lógica personalizada
    pass
```

### 3. **Integrar Novos Brokers**
```python
# Em src/broker_interface.py
def _place_real_trade(self, action, amount, symbol, expiry):
    # Sua implementação de broker
    pass
```

## 📞 Suporte e Contribuição

### 🐛 **Reportar Bugs**
- Abra uma **issue** no GitHub
- Inclua **logs** e **configurações**
- Descreva **passos para reproduzir**

### 💡 **Sugestões**
- **Feature requests** são bem-vindos
- **Pull requests** para melhorias
- **Documentação** sempre útil

### 📖 **Documentação**
- **Wiki** em desenvolvimento
- **Exemplos** de uso
- **Tutoriais** passo a passo

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para detalhes.

## 🙏 Agradecimentos

- **Comunidade de trading** por feedback
- **Contribuidores** de código aberto
- **Desenvolvedores** de bibliotecas Python

---

**⚠️ Disclaimer**: Este software é fornecido "como está" sem garantias. Trading envolve riscos significativos. Use por sua conta e risco.

**📧 Contato**: Para dúvidas técnicas, abra uma issue no GitHub.

**🌟 Se este projeto te ajudou, considere dar uma estrela!**