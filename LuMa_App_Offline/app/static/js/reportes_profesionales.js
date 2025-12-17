// Sistema de Reportes Profesionales - JavaScript
class ReportesProfesionales {
    constructor() {
        this.initializeEventListeners();
        this.loadConfiguration();
    }

    initializeEventListeners() {
        // Formulario principal
        const form = document.getElementById('reporteForm');
        if (form) {
            form.addEventListener('submit', this.handleFormSubmit.bind(this));
        }

        // Cambio de tipo de reporte
        const tipoSelect = document.getElementById('id_tipo_reporte');
        if (tipoSelect) {
            tipoSelect.addEventListener('change', this.handleTipoChange.bind(this));
        }

        // Vista previa
        const previewBtn = document.getElementById('previewBtn');
        if (previewBtn) {
            previewBtn.addEventListener('click', this.showPreview.bind(this));
        }

        // Exportación rápida
        document.querySelectorAll('.export-btn').forEach(btn => {
            btn.addEventListener('click', this.handleQuickExport.bind(this));
        });
    }

    handleFormSubmit(e) {
        e.preventDefault();
        
        const formData = new FormData(e.target);
        const submitBtn = e.target.querySelector('button[type="submit"]');
        
        // Mostrar loading
        this.showLoading(submitBtn);
        
        fetch('/reportes/generar/', {
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': this.getCSRFToken()
            }
        })
        .then(response => {
            if (response.ok) {
                return response.blob();
            }
            throw new Error('Error al generar reporte');
        })
        .then(blob => {
            this.downloadFile(blob, this.getFileName(formData));
            this.hideLoading(submitBtn);
            this.showSuccess('Reporte generado exitosamente');
        })
        .catch(error => {
            this.hideLoading(submitBtn);
            this.showError('Error al generar reporte: ' + error.message);
        });
    }

    handleTipoChange(e) {
        const tipo = e.target.value;
        this.updateFormFields(tipo);
        this.loadPreviewData(tipo);
    }

    updateFormFields(tipo) {
        const fieldsContainer = document.getElementById('dynamic-fields');
        if (!fieldsContainer) return;

        // Limpiar campos existentes
        fieldsContainer.innerHTML = '';

        // Agregar campos específicos según el tipo
        switch(tipo) {
            case 'ventas':
                this.addVentasFields(fieldsContainer);
                break;
            case 'productos':
                this.addProductosFields(fieldsContainer);
                break;
            case 'usuarios':
                this.addUsuariosFields(fieldsContainer);
                break;
            case 'inventario':
                this.addInventarioFields(fieldsContainer);
                break;
            case 'financiero':
                this.addFinancieroFields(fieldsContainer);
                break;
        }
    }

    addVentasFields(container) {
        container.innerHTML = `
            <div class="row">
                <div class="col-md-6">
                    <div class="form-group">
                        <label>Cliente Específico</label>
                        <select class="form-control" name="cliente_id">
                            <option value="">Todos los clientes</option>
                        </select>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="form-group">
                        <label>Estado del Pedido</label>
                        <select class="form-control" name="estado_pedido">
                            <option value="">Todos los estados</option>
                            <option value="pendiente">Pendiente</option>
                            <option value="completado">Completado</option>
                            <option value="cancelado">Cancelado</option>
                        </select>
                    </div>
                </div>
            </div>
        `;
    }

    addProductosFields(container) {
        container.innerHTML = `
            <div class="row">
                <div class="col-md-6">
                    <div class="form-group">
                        <label>Categoría</label>
                        <select class="form-control" name="categoria_id">
                            <option value="">Todas las categorías</option>
                        </select>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="form-group">
                        <label>Stock Mínimo</label>
                        <input type="number" class="form-control" name="stock_minimo" placeholder="0">
                    </div>
                </div>
            </div>
        `;
    }

    showPreview() {
        const formData = new FormData(document.getElementById('reporteForm'));
        
        fetch('/reportes/preview/', {
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': this.getCSRFToken()
            }
        })
        .then(response => response.json())
        .then(data => {
            this.displayPreview(data);
        })
        .catch(error => {
            this.showError('Error al cargar vista previa');
        });
    }

    displayPreview(data) {
        const modal = new bootstrap.Modal(document.getElementById('previewModal'));
        const content = document.getElementById('previewContent');
        
        content.innerHTML = `
            <div class="preview-header">
                <h4>${data.titulo}</h4>
                <p class="text-muted">${data.fecha}</p>
            </div>
            <div class="preview-stats">
                <div class="row">
                    ${data.estadisticas.map(stat => `
                        <div class="col-md-3">
                            <div class="stat-card">
                                <h5>${stat.valor}</h5>
                                <p>${stat.label}</p>
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>
            <div class="preview-table">
                <table class="table table-striped">
                    <thead>
                        <tr>
                            ${data.columnas.map(col => `<th>${col}</th>`).join('')}
                        </tr>
                    </thead>
                    <tbody>
                        ${data.filas.slice(0, 5).map(fila => `
                            <tr>
                                ${fila.map(celda => `<td>${celda}</td>`).join('')}
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
                ${data.filas.length > 5 ? `<p class="text-muted">... y ${data.filas.length - 5} filas más</p>` : ''}
            </div>
        `;
        
        modal.show();
    }

    handleQuickExport(e) {
        const btn = e.target.closest('.export-btn');
        const tipo = btn.dataset.tipo;
        const formato = btn.dataset.formato;
        
        this.showLoading(btn);
        
        fetch(`/exportar/${tipo}/${formato}/`, {
            method: 'GET',
            headers: {
                'X-CSRFToken': this.getCSRFToken()
            }
        })
        .then(response => {
            if (response.ok) {
                return response.blob();
            }
            throw new Error('Error en exportación');
        })
        .then(blob => {
            this.downloadFile(blob, `${tipo}_${new Date().toISOString().split('T')[0]}.${formato}`);
            this.hideLoading(btn);
        })
        .catch(error => {
            this.hideLoading(btn);
            this.showError('Error en exportación: ' + error.message);
        });
    }

    loadConfiguration() {
        // Cargar configuración guardada
        const savedConfig = localStorage.getItem('reportes_config');
        if (savedConfig) {
            const config = JSON.parse(savedConfig);
            this.applyConfiguration(config);
        }
    }

    saveConfiguration() {
        const form = document.getElementById('reporteForm');
        const formData = new FormData(form);
        const config = {};
        
        for (let [key, value] of formData.entries()) {
            config[key] = value;
        }
        
        localStorage.setItem('reportes_config', JSON.stringify(config));
    }

    downloadFile(blob, filename) {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
    }

    getFileName(formData) {
        const tipo = formData.get('tipo_reporte');
        const formato = formData.get('formato');
        const fecha = new Date().toISOString().split('T')[0];
        return `reporte_${tipo}_${fecha}.${formato}`;
    }

    showLoading(btn) {
        btn.disabled = true;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generando...';
    }

    hideLoading(btn) {
        btn.disabled = false;
        btn.innerHTML = btn.dataset.originalText || 'Generar Reporte';
    }

    showSuccess(message) {
        this.showToast(message, 'success');
    }

    showError(message) {
        this.showToast(message, 'error');
    }

    showToast(message, type) {
        const toast = document.createElement('div');
        toast.className = `toast align-items-center text-white bg-${type === 'success' ? 'success' : 'danger'} border-0`;
        toast.setAttribute('role', 'alert');
        toast.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        `;
        
        document.body.appendChild(toast);
        const bsToast = new bootstrap.Toast(toast);
        bsToast.show();
        
        setTimeout(() => {
            document.body.removeChild(toast);
        }, 5000);
    }

    getCSRFToken() {
        return document.querySelector('[name=csrfmiddlewaretoken]').value;
    }
}

// Inicializar cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', function() {
    new ReportesProfesionales();
});

// Funciones auxiliares para gráficos
function initializeCharts() {
    // Gráfico de ventas mensuales
    const ventasCtx = document.getElementById('ventasChart');
    if (ventasCtx) {
        new Chart(ventasCtx, {
            type: 'line',
            data: {
                labels: ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun'],
                datasets: [{
                    label: 'Ventas',
                    data: [12, 19, 3, 5, 2, 3],
                    borderColor: 'rgb(75, 192, 192)',
                    tension: 0.1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Ventas Mensuales'
                    }
                }
            }
        });
    }
}

// Validaciones de formulario
function validateReportForm() {
    const form = document.getElementById('reporteForm');
    const fechaInicio = form.querySelector('[name="fecha_inicio"]').value;
    const fechaFin = form.querySelector('[name="fecha_fin"]').value;
    
    if (new Date(fechaInicio) > new Date(fechaFin)) {
        alert('La fecha de inicio no puede ser mayor a la fecha de fin');
        return false;
    }
    
    return true;
}