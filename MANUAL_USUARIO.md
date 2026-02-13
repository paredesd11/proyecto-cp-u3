# 📖 Manual de Usuario - Sistema de Detección de Atención

**Guía práctica paso a paso para usar el sistema**

---

## 🚀 Inicio Rápido (2 pasos OBLIGATORIOS)

### ⚠️ IMPORTANTE: Debes ENTRENAR el modelo primero

El sistema ha sido diseñado para que **primero entrenes tu propio modelo** personalizado, y luego lo uses.

---

### Paso 1: Entrenar tu Modelo (OBLIGATORIO)

Abre terminal y ejecuta:

```bash
# 1. Instala las dependencias ML
pip install -r requirements_ml.txt

# 2. Ejecuta el sistema de entrenamiento
python run_ml_system.py
```

**Se abrirá el Dashboard Admin** automáticamente en tu navegador.

1. **Ingresa** con:
   - Usuario: `admin`
   - Contraseña: `admin123`

2. **Haz click en "📸 Abrir Captura de Fotos"**

3. **Tu cámara se abrirá.** Ahora captura fotos:
   
   - **ATENTO (Verde):** Mira directamente a la cámara con ojos bien abiertos → Captura 30-50 fotos
   - **DORMIDO (Rojo):** Cierra completamente los ojos → Captura 30-50 fotos  
   - **DISTRAIDO (Naranja):** Mira a los lados, gira la cabeza → Captura 30-50 fotos

4. **Cuando tengas 90+ fotos totales,** haz click en "🚀 Entrenar Modelo"

5. **Espera 1-2 minutos** mientras entrena

6. **Verás:** `✅ Modelo entrenado exitosamente! Accuracy: XX%`
   - Si accuracy < 85%: Captura más fotos y vuelve a entrenar
   - Si accuracy > 85%: ¡Perfecto! Continúa al Paso 2

### Paso 2: Usar el Sistema

**Solo después de entrenar:**

```bash
# 1. Instala las dependencias del sistema
pip install -r requirements.txt

# 2. Ejecuta el sistema
python run_system.py
```

Se abrirá automáticamente en `http://localhost:5173`

**¡Listo!** El sistema usará tu modelo personalizado para detectar tu estado de atención.

---

## 💻 Uso del Sistema Principal

### Iniciar el Sistema

1. Abre terminal/cmd
2. Navega a la carpeta del proyecto
3. Ejecuta: `python run_system.py`
4. Espera a que se abra el navegador automáticamente

### Qué verás en pantalla

```
┌─────────────────────────────────────┐
│  [TU CÁMARA]                        │
│                                     │
│  Estado: ATENTO                     │
│  EAR: 0.32                          │
│  Gaze: 0.55                         │
└─────────────────────────────────────┘
```

### Interpretación de valores

- **Estado**: Tu estado actual (ATENTO/DORMIDO/DISTRAIDO)
- **EAR**: Apertura de ojos (>0.25 = abiertos, <0.25 = cerrados)
- **Gaze**: Dirección de mirada (0.5 = centro, <0.42 o >0.58 = lados)

### Detener el Sistema

Presiona `Ctrl+C` en la terminal donde ejecutaste el sistema.

---

## 🎓 Sistema Avanzado (Machine Learning)

### ¿Para qué sirve?

El sistema avanzado te permite:
1. **Capturar fotos** con tu cámara y clasificarlas manualmente
2. **Entrenar modelos** de inteligencia artificial
3. **Ver métricas** de precisión del modelo
4. **Probar predicciones** en tiempo real

### Cómo acceder

1. Instala dependencias adicionales:
   ```bash
   pip install -r requirements_ml.txt
   ```

2. Ejecuta:
   ```bash
   python run_ml_system.py
   ```

3. Se abrirá el **Dashboard Admin** automáticamente

4. **Login**: 
   - Usuario: `admin`
   - Contraseña: `admin123`

---

## 📸 Tutorial: Capturar Fotos

### Objetivo
Crear tu propio dataset de fotos para entrenar un modelo personalizado.

### Pasos

1. **Accede al Dashboard ML**
   ```bash
   python run_ml_system.py
   ```

2. **Haz login** con `admin` / `admin123`

3. **Click en "📸 Abrir Captura de Fotos"**

4. **Tu cámara se abrirá** mostrando tu rostro en tiempo real

5. **Captura fotos según tu estado:**

   **Para ATENTO:**
   - Mira directamente a la cámara
   - Mantén los ojos bien abiertos
   - Click en botón verde "✓ ATENTO"
   - Repite 30-50 veces

   **Para DORMIDO:**
   - Cierra los ojos completamente
   - Inclina ligeramente la cabeza
   - Click en botón rojo "✗ DORMIDO"
   - Repite 30-50 veces

   **Para DISTRAIDO:**
   - Mira hacia la izquierda
   - Mira hacia la derecha
   - Gira ligeramente la cabeza
   - Click en botón naranja "⚠ DISTRAIDO"
   - Repite 30-50 veces

6. **Verás contadores** actualizándose:
   ```
   ATENTO: 35
   DORMIDO: 32
   DISTRAIDO: 28
   TOTAL: 95
   ```

7. **Cuando tengas 90+ fotos**, click en "🚀 Entrenar Modelo"

8. **Espera 1-2 minutos** mientras entrena

9. **Verás el resultado:**
   ```
   ✅ Modelo entrenado exitosamente!
   Accuracy: 96.5%
   ```

---

## 🎮 Casos de Uso Prácticos

### 1. Monitorear tu atención mientras estudias

**Objetivo:** Saber si realmente estás concentrado

```bash
python run_system.py
```

- Estudia normalmente
- El sistema grabará logs cada segundo
- Al final, revisa `logs/session_FECHA.csv` para ver estadísticas

### 2. Crear tu propio detector personalizado

**Objetivo:** Entrenar un modelo con tus propias fotos

```bash
# Paso 1: Capturar fotos
python run_ml_system.py
# Dashboard > Captura de Fotos > 50 fotos de cada estado

# Paso 2: Entrenar
# Dashboard > Entrenar Modelo

# Listo! Modelo personalizado creado
```

### 3. Comparar el modelo básico vs ML

**Objetivo:** Ver si el ML mejora la detección

1. Usa sistema principal 1 hora
2. Revisa logs: ¿detectó bien tus estados?
3. Entrena modelo ML con esos logs
4. Compara métricas de accuracy

---

## ❓ Preguntas Frecuentes

### ¿Por qué siempre sale ATENTO?

El sistema es conservador. Para que detecte DORMIDO necesita:
- 15 frames consecutivos con ojos cerrados (~0.5 segundos)

Para DISTRAIDO necesita:
- 30% del tiempo mirando fuera del centro

**Solución:** Cierra los ojos por 1 segundo completo, o mira completamente a un lado.

### ¿Puedo usar ambos sistemas al mismo tiempo?

Sí, pero en computadoras diferentes o cámaras diferentes. No pueden compartir la misma cámara simultáneamente.

### ¿Los datos se guardan?

Sí:
- **Sistema Principal:** `logs/session_FECHA.csv`
- **Fotos capturadas:** `ml_system/training_photos/`
- **Modelos entrenados:** `ml_system/models/`

### ¿Necesito internet?

No. Todo funciona offline una vez instalado.

### ¿Funciona en cualquier computadora?

Sí, si tiene:
- Python 3.10+
- Cámara web
- Windows, Mac o Linux

---

## 🎯 Guía Visual Rápida

### Sistema Principal

```
1. Terminal: python run_system.py
           ↓
2. Se abre navegador automáticamente
           ↓
3. Ves tu cámara + estado ATENTO
           ↓
4. Ctrl+C para detener
```

### Sistema ML

```
1. Terminal: python run_ml_system.py
           ↓
2. Se abre dashboard automáticamente
           ↓
3. Login: admin / admin123
           ↓
4. Opciones:
   - 📊 Ver datasets
   - 📸 Capturar fotos → Entrenar
   - 📈 Ver métricas
   - 🧪 Probar modelo
```

---

## 🔧 Soluciones Rápidas

| Problema | Solución |
|----------|----------|
| Error "module not found" | `pip install -r requirements.txt` |
| No se abre navegador | Abre manualmente `http://localhost:5173` |
| Cámara no funciona | Cierra otras apps usando cámara |
| Puerto ocupado | Reinicia computadora |
| No detecta DORMIDO | Cierra ojos 1 segundo completo |
| Dashboard no carga | Verifica puerto 8001 libre |

---

## 📞 Resumen de Comandos

```bash
# Sistema básico (usar diariamente)
python run_system.py

# Sistema ML (entrenar modelos)
python run_ml_system.py

# Solo entrenar sin interfaz
python ml_system/train_model.py
```

---

## ✅ Checklist de Primer Uso

- [ ] Instalé dependencias (`pip install -r requirements.txt`)
- [ ] Ejecuté sistema principal (`python run_system.py`)
- [ ] Vi mi cámara y estado ATENTO
- [ ] Probé cerrar ojos y ver DORMIDO
- [ ] Instalé deps ML (`pip install -r requirements_ml.txt`)
- [ ] Accedí al dashboard ML (`python run_ml_system.py`)
- [ ] Capturé al menos 30 fotos de cada estado
- [ ] Entrené mi primer modelo
- [ ] Vi accuracy >90%

---

## 🎉 ¡Felicidades!

Si completaste el checklist, ya sabes usar el sistema completo.

**Siguiente paso:** Úsalo durante 1 semana mientras estudias y revisa tus estadísticas de atención.

**Avanzado:** Entrena un modelo con tus datos y compara vs el modelo básico.

---

*Manual creado para usuarios sin experiencia técnica*  
*Versión 1.0 - Febrero 2026*
