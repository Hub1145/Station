// Main JavaScript file for the trading platform

$(document).ready(function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Auto-hide alerts after 5 seconds
    $('.alert').each(function() {
        var alert = $(this);
        setTimeout(function() {
            alert.fadeOut();
        }, 5000);
    });
    
    // Form validation
    $('form').submit(function(e) {
        var form = $(this);
        var isValid = true;
        
        // Check required fields
        form.find('input[required], select[required]').each(function() {
            if (!$(this).val()) {
                isValid = false;
                $(this).addClass('is-invalid');
            } else {
                $(this).removeClass('is-invalid');
            }
        });
        
        if (!isValid) {
            e.preventDefault();
            showAlert('Please fill in all required fields', 'danger');
        }
    });
    
    // Number input validation
    $('input[type="number"]').on('input', function() {
        var val = parseFloat($(this).val());
        var min = parseFloat($(this).attr('min'));
        var max = parseFloat($(this).attr('max'));
        
        if (min !== undefined && val < min) {
            $(this).addClass('is-invalid');
        } else if (max !== undefined && val > max) {
            $(this).addClass('is-invalid');
        } else {
            $(this).removeClass('is-invalid');
        }
    });
    
    // Confirm dangerous actions
    $('.btn-danger').click(function(e) {
        if (!confirm('Are you sure? This action cannot be undone.')) {
            e.preventDefault();
        }
    });
});

// Utility functions
function showAlert(message, type = 'info') {
    var alertHtml = `
        <div class="alert alert-${type} alert-dismissible fade show" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    $('.container').first().prepend(alertHtml);
    
    // Auto-hide after 5 seconds
    setTimeout(function() {
        $('.alert').first().fadeOut();
    }, 5000);
}

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function formatPercentage(value) {
    return (value).toFixed(1) + '%';
}

// AJAX helper function
function ajaxCall(url, method = 'GET', data = null) {
    return $.ajax({
        url: url,
        method: method,
        data: data,
        dataType: 'json',
        beforeSend: function() {
            // Show loading indicator
            $('body').addClass('loading');
        },
        complete: function() {
            // Hide loading indicator
            $('body').removeClass('loading');
        },
        error: function(xhr, status, error) {
            var message = xhr.responseJSON ? xhr.responseJSON.error : 'An error occurred';
            showAlert(message, 'danger');
        }
    });
}

// Real-time updates (if WebSocket is implemented later)
function initializeRealTimeUpdates() {
    // Placeholder for WebSocket connection
    // This would be used for real-time price updates, trade notifications, etc.
}

// Multi-select helper
function initializeMultiSelect(selector) {
    $(selector).select2({
        theme: 'bootstrap-5',
        placeholder: 'Select options...',
        allowClear: true
    });
}

// Chart helper functions
function resizeCharts() {
    // Helper function to resize charts when window is resized
    if (typeof chart !== 'undefined') {
        chart.applyOptions({ width: chart.container.clientWidth });
    }
}

$(window).resize(function() {
    resizeCharts();
});
