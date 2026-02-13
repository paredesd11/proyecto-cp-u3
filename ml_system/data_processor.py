"""
Procesador de datos para entrenamiento ML
Procesa CSVs de logs/ sin modificar código existente
"""
import pandas as pd
import glob
import os
from sklearn.model_selection import train_test_split

class DataProcessor:
    def __init__(self, logs_dir='logs'):
        self.logs_dir = logs_dir
    
    def load_all_sessions(self):
        """Carga todos los CSVs de sesiones"""
        pattern = os.path.join(self.logs_dir, 'session_*.csv')
        files = glob.glob(pattern)
        
        if not files:
            raise FileNotFoundError(f"No se encontraron sesiones en {self.logs_dir}")
        
        print(f"[DATA] Encontrados {len(files)} archivos de sesión")
        
        dfs = []
        for file in files:
            try:
                df = pd.read_csv(file)
                dfs.append(df)
            except Exception as e:
                print(f"[DATA] Error leyendo {file}: {e}")
        
        if not dfs:
            raise ValueError("No se pudieron cargar datos")
        
        combined = pd.concat(dfs, ignore_index=True)
        print(f"[DATA] Total de registros: {len(combined)}")
        return combined
    
    def prepare_dataset(self):
        """Prepara dataset de entrenamiento"""
        print("\n" + "="*50)
        print("PREPARANDO DATASET")
        print("="*50)
        
        # 1. Cargar datos
        df = self.load_all_sessions()
        
        # 2. Limpiar datos
        print(f"\n[LIMPIEZA] Registros iniciales: {len(df)}")
        
        # Rellenar GazeScore con valor por defecto si está vacío
        if 'GazeScore' in df.columns:
            gaze_nulls = df['GazeScore'].isna().sum()
            if gaze_nulls > 0:
                print(f"[LIMPIEZA] GazeScore tiene {gaze_nulls} NaN, rellenando con 0.5")
                df['GazeScore'] = df['GazeScore'].fillna(0.5)
        
        # Eliminar NaN solo en columnas EAR y Status (críticas)
        critical_cols = ['EAR_Left', 'EAR_Right', 'EAR_Avg', 'Status']
        df = df.dropna(subset=critical_cols)
        print(f"[LIMPIEZA] Después de eliminar NaN en columnas críticas: {len(df)}")
        
        # Filtrar datos válidos (EAR debe ser positivo y menor que 1)
        df = df[(df['EAR_Avg'] > 0) & (df['EAR_Avg'] < 1)]
        print(f"[LIMPIEZA] Después de filtrar EAR válido (0 < EAR < 1): {len(df)}")
        
        # Verificar balance de clases
        print(f"\n[BALANCE] Distribución de clases:")
        print(df['Status'].value_counts())
        
        # 3. Features y target
        feature_cols = ['EAR_Left', 'EAR_Right', 'EAR_Avg', 'GazeScore']
        X = df[feature_cols]
        y = df['Status']
        
        # 4. Split train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, 
            test_size=0.2, 
            stratify=y, 
            random_state=42
        )
        
        print(f"\n[SPLIT] Train: {len(X_train)} | Test: {len(X_test)}")
        
        # 5. Guardar datasets
        os.makedirs('ml_system/datasets', exist_ok=True)
        
        train_df = pd.concat([X_train, y_train], axis=1)
        test_df = pd.concat([X_test, y_test], axis=1)
        combined_df = pd.concat([X, y], axis=1)
        
        train_df.to_csv('ml_system/datasets/train.csv', index=False)
        test_df.to_csv('ml_system/datasets/test.csv', index=False)
        combined_df.to_csv('ml_system/datasets/combined.csv', index=False)
        
        print(f"[GUARDADO] Datasets guardados en ml_system/datasets/")
        print("="*50 + "\n")
        
        return X_train, X_test, y_train, y_test

if __name__ == '__main__':
    # Test del procesador
    processor = DataProcessor()
    X_train, X_test, y_train, y_test = processor.prepare_dataset()
    print(f"✓ Procesamiento completado")
