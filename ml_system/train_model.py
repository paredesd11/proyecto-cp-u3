"""
Script de entrenamiento del modelo Random Forest
Uso independiente: python ml_system/train_model.py
"""
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import json
import os
from datetime import datetime
from data_processor import DataProcessor

def train():
    print("\n" + "="*60)
    print("   ENTRENAMIENTO DE MODELO ML - RANDOM FOREST")
    print("="*60)
    
    # 1. Procesar datos
    print("\n[FASE 1/4] Procesando datos...")
    processor = DataProcessor()
    X_train, X_test, y_train, y_test = processor.prepare_dataset()
    
    # 2. Entrenar modelo
    print("\n[FASE 2/4] Entrenando Random Forest...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1  # Usar todos los cores disponibles
    )
    
    print("   -> Configuración:")
    print(f"     - n_estimators: 100")
    print(f"     - max_depth: 10")
    print(f"     - Paralelización: automática")
    
    model.fit(X_train, y_train)
    print("   OK Modelo entrenado exitosamente")
    
    # 3. Evaluar en test set
    print("\n[FASE 3/4] Evaluando modelo...")
    y_pred = model.predict(X_test)
    
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\n   [ACCURACY] {accuracy:.2%}")
    
    # Classification report
    report = classification_report(y_test, y_pred, output_dict=True)
    print("\n   Métricas por clase:")
    for label in ['ATENTO', 'DORMIDO', 'DISTRAIDO']:
        if label in report:
            metrics = report[label]
            print(f"     {label}:")
            print(f"       - Precision: {metrics['precision']:.2%}")
            print(f"       - Recall: {metrics['recall']:.2%}")
            print(f"       - F1-Score: {metrics['f1-score']:.2%}")
    
    # Confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    print(f"\n   Matriz de Confusión:")
    print(f"   {cm}")
    
    # Feature importance
    feature_names = ['EAR_Left', 'EAR_Right', 'EAR_Avg', 'GazeScore']
    importances = model.feature_importances_
    print(f"\n   Importancia de features:")
    for name, importance in zip(feature_names, importances):
        print(f"     {name}: {importance:.3f}")
    
    # 4. Guardar modelo
    print("\n[FASE 4/4] Guardando modelo...")
    os.makedirs('ml_system/models', exist_ok=True)
    
    model_path = 'ml_system/models/attention_rf.pkl'
    joblib.dump(model, model_path)
    print(f"   [OK] Modelo guardado: {model_path}")
    
    # Guardar metadata
    metadata = {
        'trained_at': datetime.now().isoformat(),
        'model_type': 'RandomForestClassifier',
        'accuracy': float(accuracy),
        'classification_report': report,
        'confusion_matrix': cm.tolist(),
        'feature_importance': {
            name: float(imp) for name, imp in zip(feature_names, importances)
        },
        'hyperparameters': {
            'n_estimators': 100,
            'max_depth': 10,
            'min_samples_split': 5,
            'min_samples_leaf': 2,
            'random_state': 42
        },
        'train_size': len(X_train),
        'test_size': len(X_test)
    }
    
    metadata_path = 'ml_system/models/metadata.json'
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    print(f"   [OK] Metadata guardada: {metadata_path}")
    
    print("\n" + "="*60)
    print("   [COMPLETADO] ENTRENAMIENTO EXITOSO")
    print("="*60)
    print(f"\n   Modelo listo: {model_path}")
    print(f"   Accuracy: {accuracy:.2%}\n")

if __name__ == '__main__':
    try:
        train()
    except Exception as e:
        print(f"\n[ERROR] ERROR EN ENTRENAMIENTO: {e}")
        import traceback
        traceback.print_exc()
