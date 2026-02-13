// Admin Dashboard JavaScript
const API_URL = 'http://localhost:8001/api';

// Verificar autenticación
function checkAuth() {
    const token = localStorage.getItem('admin_token');
    if (!token) {
        window.location.href = 'login.html';
        return false;
    }
    return true;
}

// Logout
document.getElementById('logout-btn').addEventListener('click', () => {
    localStorage.removeItem('admin_token');
    localStorage.removeItem('admin_role');
    window.location.href = 'login.html';
});

// Cargar datasets
async function loadDatasets() {
    try {
        const response = await fetch(`${API_URL}/training/datasets`);
        const data = await response.json();

        const loadingDiv = document.getElementById('datasets-loading');
        const listDiv = document.getElementById('datasets-list');

        loadingDiv.classList.add('hidden');
        listDiv.classList.remove('hidden');

        if (data.total === 0) {
            listDiv.innerHTML = '<p>No hay datasets disponibles. Graba sesiones primero.</p>';
            return;
        }

        listDiv.innerHTML = `
            <p><strong>Total:</strong> ${data.total} sesiones</p>
            <ul>
                ${data.datasets.map(d => `
                    <li>
                        <span>${d.filename}</span>
                        <span>${d.size_kb} KB</span>
                    </li>
                `).join('')}
            </ul>
        `;
    } catch (error) {
        console.error('Error cargando datasets:', error);
        document.getElementById('datasets-loading').textContent =
            'Error cargando datasets: ' + error.message;
    }
}

// Entrenar modelo
document.getElementById('train-btn').addEventListener('click', async () => {
    const btn = document.getElementById('train-btn');
    const statusDiv = document.getElementById('training-status');
    const outputDiv = document.getElementById('training-output');

    // Deshabilitar botón
    btn.disabled = true;
    btn.textContent = '⏳ Entrenando...';

    statusDiv.innerHTML = '<div class="loading">Entrenamiento en progreso...</div>';
    statusDiv.classList.remove('hidden');
    outputDiv.classList.add('hidden');

    try {
        const response = await fetch(`${API_URL}/training/train`, {
            method: 'POST'
        });

        const data = await response.json();

        if (response.ok) {
            statusDiv.innerHTML = '<div class="success">✅ Modelo entrenado exitosamente!</div>';
            outputDiv.innerHTML = `<pre>${data.output}</pre>`;
            outputDiv.classList.remove('hidden');

            // Recargar métricas
            await loadMetrics();
        } else {
            statusDiv.innerHTML = `<div class="error">❌ Error: ${data.detail.message || data.detail}</div>`;
            if (data.detail.output) {
                outputDiv.innerHTML = `<pre>${data.detail.output}</pre>`;
                outputDiv.classList.remove('hidden');
            }
        }
    } catch (error) {
        statusDiv.innerHTML = `<div class="error">❌ Error: ${error.message}</div>`;
    } finally {
        btn.disabled = false;
        btn.textContent = '🚀 Iniciar Entrenamiento';
    }
});

// Cargar métricas
async function loadMetrics() {
    try {
        const response = await fetch(`${API_URL}/training/metrics`);

        const loadingDiv = document.getElementById('metrics-loading');
        const contentDiv = document.getElementById('metrics-content');

        loadingDiv.classList.add('hidden');

        if (!response.ok) {
            contentDiv.innerHTML = '<p>No hay modelo entrenado aún. Entrena un modelo primero.</p>';
            contentDiv.classList.remove('hidden');
            return;
        }

        const data = await response.json();

        const trainedDate = new Date(data.trained_at).toLocaleString('es-ES');

        contentDiv.innerHTML = `
            <div class="metric-grid">
                <div class="metric-item">
                    <div class="metric-value">${(data.accuracy * 100).toFixed(2)}%</div>
                    <div class="metric-label">Accuracy</div>
                </div>
                <div class="metric-item">
                    <div class="metric-value">${data.train_size}</div>
                    <div class="metric-label">Train Samples</div>
                </div>
                <div class="metric-item">
                    <div class="metric-value">${data.test_size}</div>
                    <div class="metric-label">Test Samples</div>
                </div>
            </div>
            
            <p style="margin-top: 1rem;"><strong>Fecha entrenamiento:</strong> ${trainedDate}</p>
            
            <details style="margin-top: 1rem;">
                <summary style="cursor: pointer; font-weight: 600;">Ver métricas detalladas</summary>
                <pre style="margin-top: 0.5rem; background: #f1f5f9; padding: 1rem; border-radius: 6px; overflow-x: auto;">${JSON.stringify(data.classification_report, null, 2)}</pre>
            </details>
            
            <details style="margin-top: 1rem;">
                <summary style="cursor: pointer; font-weight: 600;">Feature Importance</summary>
                <div style="margin-top: 0.5rem;">
                    ${Object.entries(data.feature_importance).map(([name, value]) => `
                        <div style="display: flex; justify-content: space-between; padding: 0.5rem; background: #f1f5f9; margin-bottom: 0.25rem; border-radius: 4px;">
                            <span><strong>${name}</strong></span>
                            <span>${(value * 100).toFixed(1)}%</span>
                        </div>
                    `).join('')}
                </div>
            </details>
        `;

        contentDiv.classList.remove('hidden');
    } catch (error) {
        console.error('Error cargando métricas:', error);
        document.getElementById('metrics-loading').textContent =
            'Error cargando métricas';
    }
}

// Probar inferencia
document.getElementById('predict-btn').addEventListener('click', async () => {
    const earLeft = parseFloat(document.getElementById('ear-left').value);
    const earRight = parseFloat(document.getElementById('ear-right').value);
    const earAvg = parseFloat(document.getElementById('ear-avg').value);
    const gazeScore = parseFloat(document.getElementById('gaze-score').value);

    const resultDiv = document.getElementById('prediction-result');
    resultDiv.innerHTML = '<div class="loading">Prediciendo...</div>';
    resultDiv.classList.remove('hidden');

    try {
        const response = await fetch(`${API_URL}/inference/predict`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                ear_left: earLeft,
                ear_right: earRight,
                ear_avg: earAvg,
                gaze_score: gazeScore
            })
        });

        if (!response.ok) {
            const error = await response.json();
            resultDiv.innerHTML = `<div class="error">${error.detail}</div>`;
            return;
        }

        const data = await response.json();

        resultDiv.innerHTML = `
            <div class="prediction-status status-${data.prediction}">
                ${data.prediction}
            </div>
            
            <h3>Probabilidades:</h3>
            ${Object.entries(data.probabilities).map(([cls, prob]) => `
                <div style="display: flex; justify-content: space-between; padding: 0.5rem; background: white; margin-bottom: 0.25rem; border-radius: 4px;">
                    <span><strong>${cls}</strong></span>
                    <span>${(prob * 100).toFixed(2)}%</span>
                </div>
            `).join('')}
        `;
    } catch (error) {
        resultDiv.innerHTML = `<div class="error">Error: ${error.message}</div>`;
    }
});

// Upload CSV files
async function uploadCSV() {
    const input = document.getElementById('csv-upload');
    const files = input.files;

    if (files.length === 0) {
        alert('Por favor selecciona archivos CSV');
        return;
    }

    const statusDiv = document.getElementById('upload-status');
    statusDiv.style.display = 'block';
    statusDiv.innerHTML = '📤 Subiendo archivos...';

    let uploaded = 0;

    for (const file of files) {
        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch(`${API_URL}/training/upload-csv`, {
                method: 'POST',
                body: formData
            });

            if (response.ok) {
                uploaded++;
            }
        } catch (error) {
            console.error('Error:', error);
        }
    }

    statusDiv.innerHTML = `✅ ${uploaded}/${files.length} archivos CSV subidos`;
    input.value = '';
    loadDatasets(); // Recargar lista de datasets
}

// Upload photos
async function uploadPhotos() {
    const input = document.getElementById('photo-upload');
    const stateSelect = document.getElementById('photo-state');
    const files = input.files;
    const state = stateSelect.value;

    if (files.length === 0) {
        alert('Por favor selecciona fotos');
        return;
    }

    const statusDiv = document.getElementById('upload-status');
    statusDiv.style.display = 'block';
    statusDiv.innerHTML = '📤 Subiendo fotos...';

    const formData = new FormData();
    for (const file of files) {
        formData.append('files', file);
    }
    formData.append('state', state);

    try {
        const response = await fetch(`${API_URL}/training/upload-photos`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            statusDiv.innerHTML = `✅ ${data.count} fotos de ${state} subidas`;
            input.value = '';
        } else {
            statusDiv.innerHTML = `❌ Error: ${data.detail}`;
        }
    } catch (error) {
        statusDiv.innerHTML = `❌ Error: ${error.message}`;
    }
}

// Inicializar
if (checkAuth()) {
    loadDatasets();
    loadMetrics();
}
