# 🚀 Guia de Início Rápido

## ⚡ Execução em 5 Minutos

### 1. **Instalar Dependências**
```bash
pip install -r requirements.txt
```

### 2. **Executar Demonstração**
```bash
python example_usage.py
```

### 3. **Iniciar Robô**
```bash
python binary_options_bot.py
```

## 🎯 Funcionalidades Principais

### ✅ **Análise Técnica**
- RSI, MACD, Bollinger Bands
- Stochastic, ATR, Williams %R
- Análise de tendência e momentum

### ✅ **Método Wyckoff**
- Identificação de fases de mercado
- Suporte e resistência dinâmicos
- Padrões de volume específicos

### ✅ **Machine Learning**
- Ensemble de modelos (Random Forest, Gradient Boosting, Neural Networks)
- Auto-aprendizado a cada 24h
- 50+ indicadores como features

### ✅ **Gestão de Risco**
- Martingale inteligente (máximo 3 níveis)
- Stop loss dinâmico
- Controle de drawdown

## 🔧 Configuração Rápida

### **Modo Demo (Recomendado)**
```json
{
  "broker": {
    "demo": true
  }
}
```

### **Modo Real**
```json
{
  "broker": {
    "demo": false,
    "api_key": "SUA_CHAVE",
    "api_secret": "SEU_SECRETO"
  }
}
```

## 📊 Monitoramento

### **Status em Tempo Real**
```python
status = bot.get_status()
print(f"Lucro: ${status['total_profit']}")
print(f"Martingale: {status['martingale_level']}")
```

### **Gráficos Automáticos**
```python
bot.performance_tracker.generate_charts("charts/")
```

## ⚠️ **IMPORTANTE**

- **Sempre teste em modo demo primeiro**
- **Trading envolve riscos significativos**
- **Use apenas capital que pode perder**
- **Monitore o robô constantemente**

## 🆘 **Problemas Comuns**

### **Erro de Importação**
```bash
pip install -r requirements.txt
```

### **Dados Não Coletados**
- Verificar conexão com internet
- Aguardar primeiro ciclo de coleta

### **Robô Não Inicia**
- Verificar arquivo `config.json`
- Verificar permissões de arquivo

## 📞 **Suporte**

- **Issues**: GitHub
- **Documentação**: README.md
- **Testes**: `python run_tests.py`

---

**🚀 Pronto para começar! Execute `python example_usage.py` para ver o robô em ação.**