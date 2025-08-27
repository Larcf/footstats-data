#!/usr/bin/env python3
"""
Exemplo de uso do Robô de Trading para Opções Binárias
Demonstra as principais funcionalidades do sistema
"""

import time
import json
from datetime import datetime
from binary_options_bot import BinaryOptionsBot

def main():
    """Função principal de demonstração"""
    print("🤖 Robô de Trading para Opções Binárias")
    print("=" * 50)
    
    # 1. Inicializar o robô
    print("\n1. Inicializando robô...")
    bot = BinaryOptionsBot()
    
    # 2. Verificar configurações
    print("\n2. Configurações carregadas:")
    config = bot.config
    print(f"   - Símbolos: {config['trading']['symbols']}")
    print(f"   - Timeframe: {config['trading']['timeframe']}")
    print(f"   - Investimento base: ${config['trading']['investment_amount']}")
    print(f"   - Máximo martingale: {config['trading']['max_martingale']}")
    print(f"   - Modo demo: {config['broker']['demo']}")
    
    # 3. Verificar status inicial
    print("\n3. Status inicial:")
    status = bot.get_status()
    print(f"   - Robô rodando: {status['is_running']}")
    print(f"   - Posição atual: {status['current_position']}")
    print(f"   - Lucro total: ${status['total_profit']}")
    
    # 4. Testar coleta de dados
    print("\n4. Testando coleta de dados...")
    try:
        market_data = bot.data_collector.get_market_data()
        if not market_data.empty:
            print(f"   ✅ Dados coletados: {len(market_data)} candles")
            print(f"   - Último preço: ${market_data['close'].iloc[-1]:.4f}")
            print(f"   - Período: {market_data.index[0]} a {market_data.index[-1]}")
        else:
            print("   ❌ Nenhum dado coletado")
    except Exception as e:
        print(f"   ❌ Erro na coleta: {e}")
    
    # 5. Testar análise técnica
    print("\n5. Testando análise técnica...")
    try:
        if not market_data.empty:
            technical_signals = bot.technical_analyzer.analyze(market_data)
            print(f"   ✅ Análise técnica concluída")
            print(f"   - Ação: {technical_signals['action']}")
            print(f"   - Confiança: {technical_signals['confidence']:.2%}")
            print(f"   - Score: {technical_signals['score']:.1f}")
        else:
            print("   ⚠️ Dados insuficientes para análise")
    except Exception as e:
        print(f"   ❌ Erro na análise técnica: {e}")
    
    # 6. Testar análise Wyckoff
    print("\n6. Testando análise Wyckoff...")
    try:
        if not market_data.empty:
            wyckoff_signals = bot.wyckoff_analyzer.analyze(market_data)
            print(f"   ✅ Análise Wyckoff concluída")
            print(f"   - Fase: {wyckoff_signals['phase']}")
            print(f"   - Confiança: {wyckoff_signals['confidence']:.2%}")
            print(f"   - Descrição: {wyckoff_signals['description']}")
        else:
            print("   ⚠️ Dados insuficientes para análise")
    except Exception as e:
        print(f"   ❌ Erro na análise Wyckoff: {e}")
    
    # 7. Testar predição ML
    print("\n7. Testando predição ML...")
    try:
        if not market_data.empty:
            ml_predictions = bot.ml_predictor.predict(market_data)
            print(f"   ✅ Predição ML concluída")
            print(f"   - Direção: {ml_predictions['direction']}")
            print(f"   - Confiança: {ml_predictions['confidence']:.2%}")
            print(f"   - Método: {ml_predictions['ensemble_method']}")
        else:
            print("   ⚠️ Dados insuficientes para predição")
    except Exception as e:
        print(f"   ❌ Erro na predição ML: {e}")
    
    # 8. Testar gestão de risco
    print("\n8. Testando gestão de risco...")
    try:
        risk_check = bot.risk_manager.check_risk()
        print(f"   ✅ Verificação de risco: {'✅ Seguro' if risk_check else '❌ Arriscado'}")
        
        risk_summary = bot.risk_manager.get_risk_summary()
        print(f"   - Nível de risco: {risk_summary['risk_level']}")
        print(f"   - Perda diária: ${risk_summary['daily_loss']:.2f}")
        print(f"   - Drawdown máximo: {risk_summary['max_drawdown']:.2%}")
        
        recommendations = bot.risk_manager.get_trade_recommendations()
        print(f"   - Recomendações: {len(recommendations)} itens")
        for rec in recommendations[:3]:  # Mostrar apenas as 3 primeiras
            print(f"     • {rec}")
            
    except Exception as e:
        print(f"   ❌ Erro na gestão de risco: {e}")
    
    # 9. Testar interface do broker
    print("\n9. Testando interface do broker...")
    try:
        # Testar conexão
        connection = bot.broker_interface.test_connection()
        print(f"   ✅ Conexão: {'✅ OK' if connection else '❌ Falhou'}")
        
        # Obter saldo
        balance = bot.broker_interface.get_account_balance()
        print(f"   - Saldo: ${balance['balance']:.2f} {balance['currency']}")
        print(f"   - Modo: {'Demo' if balance['demo'] else 'Real'}")
        
        # Obter símbolos disponíveis
        symbols = bot.broker_interface.get_symbols()
        print(f"   - Símbolos disponíveis: {len(symbols)}")
        
    except Exception as e:
        print(f"   ❌ Erro na interface do broker: {e}")
    
    # 10. Simular um ciclo de trading
    print("\n10. Simulando ciclo de trading...")
    try:
        # Executar um ciclo
        bot._trading_cycle()
        print("   ✅ Ciclo de trading executado")
        
        # Verificar status após o ciclo
        status_after = bot.get_status()
        print(f"   - Posição atual: {status_after['current_position']}")
        print(f"   - Lucro total: ${status_after['total_profit']}")
        
    except Exception as e:
        print(f"   ❌ Erro no ciclo de trading: {e}")
    
    # 11. Mostrar resumo final
    print("\n" + "=" * 50)
    print("📊 RESUMO FINAL")
    print("=" * 50)
    
    final_status = bot.get_status()
    print(f"🤖 Status do Robô: {'🟢 Rodando' if final_status['is_running'] else '🔴 Parado'}")
    print(f"💰 Lucro Total: ${final_status['total_profit']:.2f}")
    print(f"📈 Nível Martingale: {final_status['martingale_level']}")
    
    if final_status['current_position']:
        pos = final_status['current_position']
        print(f"📊 Posição Ativa: {pos['action'].upper()} {pos['amount']} - {pos['entry_time']}")
    
    # 12. Opções de controle
    print("\n" + "=" * 50)
    print("🎮 CONTROLES")
    print("=" * 50)
    print("1. Para iniciar o robô: bot.start()")
    print("2. Para parar o robô: bot.stop()")
    print("3. Para ver status: bot.get_status()")
    print("4. Para gerar gráficos: bot.performance_tracker.generate_charts()")
    print("5. Para salvar dados: bot.risk_manager.save_risk_data()")
    
    print("\n✅ Demonstração concluída!")
    print("🚀 O robô está pronto para uso!")

def demo_trading_session():
    """Demonstra uma sessão de trading completa"""
    print("\n🎯 DEMONSTRAÇÃO DE SESSÃO DE TRADING")
    print("=" * 50)
    
    bot = BinaryOptionsBot()
    
    # Simular alguns ciclos de trading
    for i in range(3):
        print(f"\n🔄 Ciclo {i+1}/3")
        print("-" * 30)
        
        try:
            # Executar ciclo
            bot._trading_cycle()
            
            # Mostrar status
            status = bot.get_status()
            print(f"   Posição: {status['current_position']}")
            print(f"   Lucro: ${status['total_profit']:.2f}")
            print(f"   Martingale: {status['martingale_level']}")
            
            # Aguardar um pouco
            time.sleep(2)
            
        except Exception as e:
            print(f"   ❌ Erro: {e}")
    
    print("\n✅ Sessão de demonstração concluída!")

if __name__ == "__main__":
    try:
        # Executar demonstração principal
        main()
        
        # Perguntar se quer ver sessão de trading
        print("\n" + "=" * 50)
        response = input("🎯 Deseja ver uma demonstração de sessão de trading? (s/n): ")
        
        if response.lower() in ['s', 'sim', 'y', 'yes']:
            demo_trading_session()
        
        print("\n👋 Obrigado por usar o Robô de Trading!")
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Demonstração interrompida pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro na demonstração: {e}")
        print("🔧 Verifique se todas as dependências estão instaladas")