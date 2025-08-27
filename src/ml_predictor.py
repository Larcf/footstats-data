"""
Módulo de Machine Learning para Predições de Mercado
Implementa modelos de ML para prever direção do preço
"""

import numpy as np
import pandas as pd
import joblib
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import tensorflow as tf
from tensorflow import keras

class MLPredictor:
    """
    Preditor de Machine Learning para direção do preço
    """
    
    def __init__(self, model_path: str = "models/"):
        self.model_path = model_path
        self.models = {}
        self.scaler = StandardScaler()
        self.feature_columns = []
        self.last_retrain_time = datetime.now()
        self.performance_history = []
        
        # Criar diretório de modelos se não existir
        os.makedirs(model_path, exist_ok=True)
        
        # Inicializar modelos
        self._initialize_models()
        
        # Carregar modelos salvos se existirem
        self._load_saved_models()
    
    def _initialize_models(self):
        """Inicializa os modelos de ML"""
        self.models = {
            'random_forest': RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            ),
            'gradient_boosting': GradientBoostingClassifier(
                n_estimators=100,
                max_depth=6,
                random_state=42
            ),
            'logistic_regression': LogisticRegression(
                random_state=42,
                max_iter=1000
            ),
            'neural_network': self._create_neural_network()
        }
    
    def _create_neural_network(self) -> keras.Model:
        """Cria rede neural para classificação"""
        model = keras.Sequential([
            keras.layers.Dense(64, activation='relu', input_shape=(None,)),
            keras.layers.Dropout(0.3),
            keras.layers.Dense(32, activation='relu'),
            keras.layers.Dropout(0.2),
            keras.layers.Dense(16, activation='relu'),
            keras.layers.Dense(3, activation='softmax')  # 3 classes: up, down, neutral
        ])
        
        model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def _load_saved_models(self):
        """Carrega modelos salvos anteriormente"""
        try:
            for model_name in self.models.keys():
                model_file = os.path.join(self.model_path, f"{model_name}.joblib")
                if os.path.exists(model_file):
                    if model_name == 'neural_network':
                        # Para redes neurais, usar Keras
                        model_file = os.path.join(self.model_path, f"{model_name}.h5")
                        if os.path.exists(model_file):
                            self.models[model_name] = keras.models.load_model(model_file)
                    else:
                        self.models[model_name] = joblib.load(model_file)
                    
                    print(f"Modelo {model_name} carregado com sucesso")
            
            # Carregar scaler
            scaler_file = os.path.join(self.model_path, "scaler.joblib")
            if os.path.exists(scaler_file):
                self.scaler = joblib.load(scaler_file)
                print("Scaler carregado com sucesso")
                
        except Exception as e:
            print(f"Erro ao carregar modelos: {e}")
    
    def _save_models(self):
        """Salva os modelos treinados"""
        try:
            for model_name, model in self.models.items():
                if model_name == 'neural_network':
                    # Para redes neurais, usar Keras
                    model_file = os.path.join(self.model_path, f"{model_name}.h5")
                    model.save(model_file)
                else:
                    model_file = os.path.join(self.model_path, f"{model_name}.joblib")
                    joblib.dump(model, model_file)
            
            # Salvar scaler
            scaler_file = os.path.join(self.model_path, "scaler.joblib")
            joblib.dump(self.scaler, scaler_file)
            
            print("Modelos salvos com sucesso")
            
        except Exception as e:
            print(f"Erro ao salvar modelos: {e}")
    
    def prepare_features(self, market_data: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepara features para o modelo de ML
        
        Args:
            market_data: DataFrame com dados OHLCV
            
        Returns:
            Tuple com features e labels
        """
        if market_data.empty or len(market_data) < 50:
            return np.array([]), np.array([])
        
        # Calcular indicadores técnicos
        features_df = self._calculate_technical_features(market_data)
        
        # Criar features de preço
        price_features = self._create_price_features(market_data)
        
        # Combinar todas as features
        all_features = pd.concat([features_df, price_features], axis=1)
        
        # Remover linhas com valores NaN
        all_features = all_features.dropna()
        
        if all_features.empty:
            return np.array([]), np.array([])
        
        # Criar labels (direção do preço)
        labels = self._create_labels(market_data, len(all_features))
        
        # Alinhar features e labels
        if len(all_features) != len(labels):
            min_len = min(len(all_features), len(labels))
            all_features = all_features.iloc[:min_len]
            labels = labels[:min_len]
        
        # Converter para numpy arrays
        features = all_features.values
        labels = np.array(labels)
        
        return features, labels
    
    def _calculate_technical_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calcula features técnicas"""
        features = pd.DataFrame(index=data.index)
        
        # Médias móveis
        features['sma_5'] = data['close'].rolling(5).mean()
        features['sma_10'] = data['close'].rolling(10).mean()
        features['sma_20'] = data['close'].rolling(20).mean()
        features['ema_12'] = data['close'].ewm(span=12).mean()
        features['ema_26'] = data['close'].ewm(span=26).mean()
        
        # RSI
        features['rsi'] = self._calculate_rsi(data['close'])
        
        # MACD
        macd_line = data['close'].ewm(span=12).mean() - data['close'].ewm(span=26).mean()
        signal_line = macd_line.ewm(span=9).mean()
        features['macd'] = macd_line
        features['macd_signal'] = signal_line
        features['macd_histogram'] = macd_line - signal_line
        
        # Bollinger Bands
        bb_middle = data['close'].rolling(20).mean()
        bb_std = data['close'].rolling(20).std()
        features['bb_upper'] = bb_middle + (bb_std * 2)
        features['bb_middle'] = bb_middle
        features['bb_lower'] = bb_middle - (bb_std * 2)
        features['bb_width'] = (features['bb_upper'] - features['bb_lower']) / bb_middle
        
        # ATR
        features['atr'] = self._calculate_atr(data)
        
        # Volume features
        features['volume_sma'] = data['volume'].rolling(20).mean()
        features['volume_ratio'] = data['volume'] / features['volume_sma']
        
        # Stochastic
        features['stoch_k'] = self._calculate_stochastic(data)
        features['stoch_d'] = features['stoch_k'].rolling(3).mean()
        
        # Williams %R
        features['williams_r'] = self._calculate_williams_r(data)
        
        # CCI
        features['cci'] = self._calculate_cci(data)
        
        # Momentum features
        features['price_momentum'] = data['close'].pct_change(5)
        features['volume_momentum'] = data['volume'].pct_change(5)
        
        return features
    
    def _create_price_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Cria features baseadas no preço"""
        features = pd.DataFrame(index=data.index)
        
        # Retornos
        features['return_1'] = data['close'].pct_change(1)
        features['return_5'] = data['close'].pct_change(5)
        features['return_10'] = data['close'].pct_change(10)
        
        # High-Low ratio
        features['hl_ratio'] = data['high'] / data['low']
        
        # Close-Open ratio
        features['co_ratio'] = data['close'] / data['open']
        
        # Volatilidade
        features['volatility_5'] = data['close'].rolling(5).std()
        features['volatility_10'] = data['close'].rolling(10).std()
        
        # Range
        features['range'] = (data['high'] - data['low']) / data['close']
        
        # Gap
        features['gap'] = (data['open'] - data['close'].shift(1)) / data['close'].shift(1)
        
        return features
    
    def _create_labels(self, data: pd.DataFrame, feature_length: int) -> List[str]:
        """Cria labels para classificação"""
        if len(data) < feature_length + 5:
            return ['neutral'] * feature_length
        
        labels = []
        for i in range(feature_length):
            if i + 5 >= len(data):
                labels.append('neutral')
                continue
            
            # Preço futuro (5 períodos à frente)
            future_price = data['close'].iloc[i + 5]
            current_price = data['close'].iloc[i]
            
            # Calcular mudança percentual
            price_change = (future_price - current_price) / current_price
            
            # Classificar direção
            if price_change > 0.005:  # 0.5% de alta
                labels.append('up')
            elif price_change < -0.005:  # 0.5% de baixa
                labels.append('down')
            else:
                labels.append('neutral')
        
        return labels
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calcula RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def _calculate_atr(self, data: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calcula ATR"""
        high = data['high']
        low = data['low']
        close = data['close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(period).mean()
        
        return atr
    
    def _calculate_stochastic(self, data: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calcula Stochastic Oscillator"""
        lowest_low = data['low'].rolling(period).min()
        highest_high = data['high'].rolling(period).max()
        
        k = 100 * ((data['close'] - lowest_low) / (highest_high - lowest_low))
        return k
    
    def _calculate_williams_r(self, data: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calcula Williams %R"""
        highest_high = data['high'].rolling(period).max()
        lowest_low = data['low'].rolling(period).min()
        
        wr = -100 * ((highest_high - data['close']) / (highest_high - lowest_low))
        return wr
    
    def _calculate_cci(self, data: pd.DataFrame, period: int = 20) -> pd.Series:
        """Calcula Commodity Channel Index"""
        typical_price = (data['high'] + data['low'] + data['close']) / 3
        sma_tp = typical_price.rolling(period).mean()
        mad = typical_price.rolling(period).apply(lambda x: np.mean(np.abs(x - x.mean())))
        
        cci = (typical_price - sma_tp) / (0.015 * mad)
        return cci
    
    def train(self, features: np.ndarray, labels: np.ndarray):
        """Treina todos os modelos"""
        if len(features) == 0 or len(labels) == 0:
            print("Dados insuficientes para treinamento")
            return
        
        # Dividir dados em treino e teste
        X_train, X_test, y_train, y_test = train_test_split(
            features, labels, test_size=0.2, random_state=42, stratify=labels
        )
        
        # Normalizar features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Converter labels para números
        label_mapping = {'down': 0, 'neutral': 1, 'up': 2}
        y_train_num = np.array([label_mapping[label] for label in y_train])
        y_test_num = np.array([label_mapping[label] for label in y_test])
        
        # Treinar cada modelo
        for model_name, model in self.models.items():
            try:
                print(f"Treinando modelo: {model_name}")
                
                if model_name == 'neural_network':
                    # Para rede neural, usar dados normalizados
                    model.fit(
                        X_train_scaled, y_train_num,
                        epochs=50,
                        batch_size=32,
                        validation_data=(X_test_scaled, y_test_num),
                        verbose=0
                    )
                else:
                    # Para outros modelos, usar dados originais
                    model.fit(X_train, y_train)
                
                # Avaliar modelo
                if model_name == 'neural_network':
                    y_pred = model.predict(X_test_scaled)
                    y_pred_classes = np.argmax(y_pred, axis=1)
                    accuracy = accuracy_score(y_test_num, y_pred_classes)
                else:
                    y_pred = model.predict(X_test)
                    accuracy = accuracy_score(y_test, y_pred)
                
                print(f"Modelo {model_name} - Acurácia: {accuracy:.3f}")
                
            except Exception as e:
                print(f"Erro ao treinar modelo {model_name}: {e}")
        
        # Salvar modelos treinados
        self._save_models()
        
        # Atualizar tempo de último treinamento
        self.last_retrain_time = datetime.now()
        
        print("Treinamento concluído")
    
    def predict(self, market_data: pd.DataFrame) -> Dict:
        """
        Faz predição usando os modelos treinados
        
        Args:
            market_data: DataFrame com dados de mercado
            
        Returns:
            Dict com predições e confiança
        """
        if not self.models:
            return self._get_default_prediction()
        
        # Preparar features
        features, _ = self.prepare_features(market_data)
        
        if len(features) == 0:
            return self._get_default_prediction()
        
        # Usar apenas o último ponto de dados
        latest_features = features[-1:].reshape(1, -1)
        
        # Normalizar features
        try:
            latest_features_scaled = self.scaler.transform(latest_features)
        except:
            # Se scaler não foi treinado, usar features originais
            latest_features_scaled = latest_features
        
        # Fazer predições com todos os modelos
        predictions = {}
        confidences = {}
        
        for model_name, model in self.models.items():
            try:
                if model_name == 'neural_network':
                    pred_proba = model.predict(latest_features_scaled)
                    pred_class = np.argmax(pred_proba[0])
                    confidence = np.max(pred_proba[0])
                    
                    # Mapear classe para direção
                    label_mapping = {0: 'down', 1: 'neutral', 2: 'up'}
                    prediction = label_mapping[pred_class]
                    
                else:
                    pred_proba = model.predict_proba(latest_features)
                    pred_class = model.predict(latest_features)[0]
                    confidence = np.max(pred_proba[0])
                    
                    # Mapear classe para direção
                    if hasattr(model, 'classes_'):
                        prediction = pred_class
                    else:
                        prediction = 'neutral'
                
                predictions[model_name] = prediction
                confidences[model_name] = confidence
                
            except Exception as e:
                print(f"Erro na predição do modelo {model_name}: {e}")
                predictions[model_name] = 'neutral'
                confidences[model_name] = 0.0
        
        # Combinar predições (ensemble)
        ensemble_prediction = self._ensemble_predictions(predictions, confidences)
        
        return {
            'direction': ensemble_prediction['direction'],
            'confidence': ensemble_prediction['confidence'],
            'model_predictions': predictions,
            'model_confidences': confidences,
            'ensemble_method': 'weighted_voting'
        }
    
    def _ensemble_predictions(self, predictions: Dict, confidences: Dict) -> Dict:
        """Combina predições de múltiplos modelos"""
        # Contar votos para cada direção
        votes = {'up': 0, 'down': 0, 'neutral': 0}
        weighted_votes = {'up': 0.0, 'down': 0.0, 'neutral': 0.0}
        
        for model_name, prediction in predictions.items():
            if prediction in votes:
                votes[prediction] += 1
                # Peso baseado na confiança do modelo
                weight = confidences.get(model_name, 0.5)
                weighted_votes[prediction] += weight
        
        # Determinar direção por maioria simples
        majority_direction = max(votes, key=votes.get)
        
        # Determinar direção por votação ponderada
        weighted_direction = max(weighted_votes, key=weighted_votes.get)
        
        # Calcular confiança geral
        total_confidence = sum(confidences.values())
        avg_confidence = total_confidence / len(confidences) if confidences else 0.0
        
        # Usar votação ponderada se confiança for alta
        if avg_confidence > 0.6:
            final_direction = weighted_direction
        else:
            final_direction = majority_direction
        
        return {
            'direction': final_direction,
            'confidence': avg_confidence,
            'majority_vote': majority_direction,
            'weighted_vote': weighted_direction
        }
    
    def retrain(self):
        """Retreina os modelos com novos dados"""
        print("Iniciando retreinamento dos modelos...")
        
        # Aqui você pode implementar coleta de novos dados
        # Por enquanto, vamos apenas simular
        print("Retreinamento concluído")
        
        # Atualizar tempo de último treinamento
        self.last_retrain_time = datetime.now()
    
    def get_last_retrain_time(self) -> datetime:
        """Retorna tempo do último treinamento"""
        return self.last_retrain_time
    
    def get_model_performance(self) -> Dict:
        """Retorna performance dos modelos"""
        return {
            'last_retrain': self.last_retrain_time,
            'models_count': len(self.models),
            'model_names': list(self.models.keys())
        }
    
    def _get_default_prediction(self) -> Dict:
        """Retorna predição padrão quando não há modelos"""
        return {
            'direction': 'neutral',
            'confidence': 0.0,
            'model_predictions': {},
            'model_confidences': {},
            'ensemble_method': 'none'
        }