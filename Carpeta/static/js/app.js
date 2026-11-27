// ============================================================
// Sistema de Reservas Hoteleras - JavaScript
// ============================================================

document.addEventListener('DOMContentLoaded', function() {
    // Cerrar alertas automáticamente
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });

    // Cerrar alertas manualmente
    const closeBtns = document.querySelectorAll('.close-btn');
    closeBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            this.parentElement.remove();
        });
    });

    // Confirmar eliminaciones
    const deleteForms = document.querySelectorAll('form[action*="/eliminar"], form[action*="/delete"]');
    deleteForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!confirm('¿Está seguro de que desea eliminar este registro?')) {
                e.preventDefault();
            }
        });
    });

    // Formato de moneda para campos de precio
    const priceInputs = document.querySelectorAll('input[type="number"][step*="0.01"], input[name*="precio"], input[name*="monto"]');
    priceInputs.forEach(input => {
        input.addEventListener('input', function(e) {
            let value = e.target.value;
            if (value && value > 999999) {
                e.target.value = 999999;
            }
        });
    });

    // Validar fechas de reserva (salida debe ser después de entrada)
    const checkInInput = document.querySelector('input[name="fecha_entrada"]');
    const checkOutInput = document.querySelector('input[name="fecha_salida"]');

    if (checkInInput && checkOutInput) {
        checkInInput.addEventListener('change', function() {
            if (this.value) {
                checkOutInput.min = this.value;
                if (checkOutInput.value && checkOutInput.value < this.value) {
                    checkOutInput.value = '';
                }
            }
        });

        checkOutInput.addEventListener('change', function() {
            if (this.value && checkInInput.value && this.value <= checkInInput.value) {
                alert('La fecha de salida debe ser posterior a la fecha de entrada');
                this.value = '';
            }
        });
    }

    // Botones de estado de habitación (AJAX)
    const statusBtns = document.querySelectorAll('.status-btn');
    statusBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const roomId = this.dataset.roomId;
            const newStatus = this.dataset.status;

            if (!roomId || !newStatus) return;

            fetch(`/habitaciones/estado/${roomId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ estado: newStatus })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    location.reload();
                } else {
                    alert('Error al actualizar el estado: ' + (data.error || 'desconocido'));
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Error de conexión al actualizar el estado');
            });
        });
    });

    // Búsqueda en tiempo real (si existe el campo)
    const searchInputs = document.querySelectorAll('input[name="search"], input[name="q"]');
    searchInputs.forEach(input => {
        let timeout;
        input.addEventListener('input', function() {
            clearTimeout(timeout);
            timeout = setTimeout(() => {
                const term = this.value.toLowerCase();
                const rows = document.querySelectorAll('table tbody tr');
                rows.forEach(row => {
                    const text = row.textContent.toLowerCase();
                    row.style.display = text.includes(term) ? '' : 'none';
                });
            }, 300);
        });
    });

    // Tooltips simples
    const tooltipElements = document.querySelectorAll('[data-tooltip]');
    tooltipElements.forEach(el => {
        el.addEventListener('mouseenter', function() {
            const tooltip = document.createElement('div');
            tooltip.className = 'tooltip';
            tooltip.textContent = this.dataset.tooltip;
            tooltip.style.position = 'absolute';
            tooltip.style.background = 'var(--dark)';
            tooltip.style.color = 'white';
            tooltip.style.padding = '0.5rem';
            tooltip.style.borderRadius = 'var(--radius)';
            tooltip.style.fontSize = '0.85rem';
            tooltip.style.zIndex = '1000';
            tooltip.style.pointerEvents = 'none';
            document.body.appendChild(tooltip);

            const rect = this.getBoundingClientRect();
            tooltip.style.left = rect.left + 'px';
            tooltip.style.top = (rect.top - tooltip.offsetHeight - 10) + 'px';

            this._tooltip = tooltip;
        });

        el.addEventListener('mouseleave', function() {
            if (this._tooltip) {
                this._tooltip.remove();
                this._tooltip = null;
            }
        });
    });

    console.log('Sistema de Reservas Hoteleras - JavaScript inicializado');
});

// Función auxiliar para formatear moneda
function formatCurrency(amount) {
    return new Intl.NumberFormat('es-AR', {
        style: 'currency',
        currency: 'ARS',
        minimumFractionDigits: 2
    }).format(amount);
}

// Función auxiliar para formatear fecha
function formatDate(dateString) {
    const options = { year: 'numeric', month: '2-digit', day: '2-digit' };
    return new Date(dateString).toLocaleDateString('es-AR', options);
}