// Service Worker registration
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/static/js/service-worker.js')
      .then(registration => {
        console.log('Service Worker registrado:', registration);
      })
      .catch(error => {
        console.error('Error registrando Service Worker:', error);
      });
  });
}

// PWA install prompt
let deferredPrompt;
window.addEventListener('beforeinstallprompt', event => {
  event.preventDefault();
  deferredPrompt = event;
  showInstallButton();
});

function showInstallButton() {
  // Aquí puedes mostrar un botón de instalación personalizado
  console.log('La aplicación puede ser instalada');
}

// Elements
const uploadArea = document.getElementById('uploadArea');
const imageInput = document.getElementById('imageInput');
const previewSection = document.getElementById('previewSection');
const previewImage = document.getElementById('previewImage');
const analyzeBtn = document.getElementById('analyzeBtn');
const resetBtn = document.getElementById('resetBtn');
const resultsSection = document.getElementById('resultsSection');
const resultsContent = document.getElementById('resultsContent');

// Upload area listeners
uploadArea.addEventListener('click', () => {
  imageInput.click();
});

uploadArea.addEventListener('dragover', event => {
  event.preventDefault();
  uploadArea.style.backgroundColor = 'rgba(33, 150, 243, 0.15)';
});

uploadArea.addEventListener('dragleave', () => {
  uploadArea.style.backgroundColor = 'rgba(33, 150, 243, 0.05)';
});

uploadArea.addEventListener('drop', event => {
  event.preventDefault();
  uploadArea.style.backgroundColor = 'rgba(33, 150, 243, 0.05)';
  const files = event.dataTransfer.files;
  if (files.length > 0) {
    handleImageSelect(files[0]);
  }
});

imageInput.addEventListener('change', event => {
  const files = event.target.files;
  if (files.length > 0) {
    handleImageSelect(files[0]);
  }
});

function handleImageSelect(file) {
  if (!file.type.startsWith('image/')) {
    alert('Por favor selecciona un archivo de imagen');
    return;
  }

  const reader = new FileReader();
  reader.onload = event => {
    previewImage.src = event.target.result;
    previewSection.style.display = 'block';
    resultsSection.style.display = 'none';
    document.querySelector('.upload-section').style.display = 'none';
  };
  reader.readAsDataURL(file);
}

analyzeBtn.addEventListener('click', async () => {
  if (!imageInput.files.length) {
    alert('Por favor selecciona una imagen');
    return;
  }

  const formData = new FormData();
  formData.append('image', imageInput.files[0]);

  resultsSection.style.display = 'block';
  resultsContent.innerHTML = '<div class="loading">Analizando tu imagen...</div>';

  try {
    const response = await fetch('/api/analyze', {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      throw new Error('Error en el análisis');
    }

    const data = await response.json();
    displayResults(data);
  } catch (error) {
    console.error('Error:', error);
    resultsContent.innerHTML = `<div style="color: var(--danger-color); padding: 1rem;">Error: ${error.message}</div>`;
  }
});

resetBtn.addEventListener('click', () => {
  imageInput.value = '';
  previewSection.style.display = 'none';
  resultsSection.style.display = 'none';
  document.querySelector('.upload-section').style.display = 'block';
});

function displayResults(data) {
  let html = '';

  if (data.error) {
    html = `<div style="color: var(--danger-color); padding: 1rem;">${data.error}</div>`;
  } else {
    // Mostrar información del análisis
    if (data.body_type) {
      html += `
        <div style="grid-column: 1 / -1; padding: 1rem; background: #f0f0f0; border-radius: 8px;">
          <h3>Tipo de cuerpo detectado: <strong>${data.body_type}</strong></h3>
          <p>Confianza: ${(data.body_type_confidence * 100).toFixed(2)}%</p>
        </div>
      `;
    }

    // Mostrar recomendaciones
    if (data.recommendations && data.recommendations.length > 0) {
      data.recommendations.forEach((rec, index) => {
        html += `
          <div class="result-card">
            <h3>${rec.style || 'Recomendación ' + (index + 1)}</h3>
            <p>${rec.description || 'Estilo recomendado para tu tipo de cuerpo'}</p>
            ${rec.confidence ? `<span class="confidence">${(rec.confidence * 100).toFixed(0)}% confianza</span>` : ''}
          </div>
        `;
      });
    }
  }

  resultsContent.innerHTML = html || '<p>No se obtuvieron resultados</p>';
}

// Cargar datos iniciales
document.addEventListener('DOMContentLoaded', () => {
  console.log('App cargada');
  // Aquí puedes cargar datos iniciales de tu API
});
