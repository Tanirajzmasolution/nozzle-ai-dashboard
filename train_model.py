import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib
import warnings
warnings.filterwarnings('ignore')

from features import FeatureExtractor
from buffer import RingBuffer

class ModelTrainer:
    def __init__(self):
        self.feature_extractor = FeatureExtractor()
        self.buffer = RingBuffer(window_size=60)
        
    def load_and_preprocess_data(self, file_path: str):
        """Load and preprocess the AI4I2020 dataset"""
        print("Loading data...")
        df = pd.read_csv(file_path)
        
        # Map dataset columns to canonical names
        column_mapping = {
            'Air temperature [K]': 'temperature',
            'Process temperature [K]': 'process_temperature', 
            'Rotational speed [rpm]': 'rotational_speed',
            'Torque [Nm]': 'torque',
            'Tool wear [min]': 'tool_wear'
        }
        
        # Rename columns
        df = df.rename(columns=column_mapping)
        
        # Create synthetic pressure and flow rate for demonstration
        df['pressure'] = 100 + 0.1 * df['torque'] + np.random.normal(0, 5, len(df))
        df['flow_rate'] = 50 + 0.05 * df['rotational_speed'] + np.random.normal(0, 2, len(df))
        df['motor_current'] = 10 + 0.1 * df['torque'] + np.random.normal(0, 1, len(df))
        df['vibration'] = 2 + 0.01 * df['tool_wear'] + np.random.normal(0, 0.5, len(df))
        df['nozzle_position'] = 50  # Fixed position for demo
        
        return df
    
    def create_training_features(self, df: pd.DataFrame):
        """Create features from the dataset for training"""
        print("Creating training features...")
        
        # Use only healthy data for training (assuming Type == 'L' is normal)
        healthy_data = df[df['Type'] == 'L'].copy()
        
        features_list = []
        
        # Simulate window-based feature extraction
        for i in range(len(healthy_data) - 59):  # 60-point windows
            window_data = []
            for j in range(60):
                idx = i + j
                row = healthy_data.iloc[idx]
                window_data.append({
                    'pressure': row['pressure'],
                    'temperature': row['temperature'],
                    'flow_rate': row['flow_rate'],
                    'motor_current': row['motor_current'],
                    'vibration': row['vibration'],
                    'nozzle_position': row['nozzle_position']
                })
            
            # Extract features from window
            features = self.feature_extractor.extract_features(window_data)
            if len(features) > 0:
                features_list.append(features)
        
        return np.array(features_list)
    
    def train_isolation_forest(self, features: np.ndarray, contamination: float = 0.1):
        """Train Isolation Forest model"""
        print("Training Isolation Forest...")
        
        model = IsolationForest(
            n_estimators=100,
            max_samples='auto',
            contamination=contamination,
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(features)
        return model
    
    def train_pca_model(self, features: np.ndarray, n_components: int = 5):
        """Train PCA model for monitoring"""
        print("Training PCA model...")
        
        scaler = StandardScaler()
        scaled_features = scaler.fit_transform(features)
        
        pca = PCA(n_components=n_components, random_state=42)
        pca.fit(scaled_features)
        
        return pca, scaler
    
    def evaluate_model(self, model, features: np.ndarray):
        """Evaluate model performance"""
        scores = model.decision_function(features)
        predictions = model.predict(features)
        
        print(f"Number of samples: {len(features)}")
        print(f"Anomaly score range: {scores.min():.3f} to {scores.max():.3f}")
        print(f"Estimated anomalies: {(predictions == -1).sum()} ({(predictions == -1).mean()*100:.1f}%)")
        
        return scores
    
    def save_models(self, isolation_forest, pca_model, scaler, baseline_forest=None):
        """Save trained models"""
        print("Saving models...")
        
        joblib.dump(isolation_forest, 'isolation_forest_v1.pkl')
        joblib.dump(pca_model, 'pca_model_v1.pkl')
        joblib.dump(scaler, 'scaler_v1.pkl')
        
        if baseline_forest:
            joblib.dump(baseline_forest, 'baseline_isoforest.pkl')
        
        print("Models saved successfully!")
    
    def train(self, data_path: str = 'ai4i2020.csv'):
        """Main training pipeline"""
        try:
            # Load data
            df = self.load_and_preprocess_data(data_path)
            print(f"Loaded dataset with {len(df)} rows")
            
            # Create features
            features = self.create_training_features(df)
            print(f"Created {len(features)} feature windows")
            
            if len(features) == 0:
                raise ValueError("No features generated from data")
            
            # Train models
            isolation_forest = self.train_isolation_forest(features)
            pca_model, scaler = self.train_pca_model(features)
            
            # Evaluate
            print("\nModel Evaluation:")
            self.evaluate_model(isolation_forest, features)
            
            # Save models
            self.save_models(isolation_forest, pca_model, scaler)
            
            print("\nTraining completed successfully!")
            
        except Exception as e:
            print(f"Training failed: {str(e)}")
            raise

def main():
    """Main training execution"""
    trainer = ModelTrainer()
    trainer.train()

if __name__ == "__main__":
    main()