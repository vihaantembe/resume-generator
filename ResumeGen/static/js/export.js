/**
 * JavaScript for PDF and Word export functionality.
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize export functionality
    initializeExport();
});

function initializeExport() {
    // Get all export buttons
    const exportPdfBtn = document.getElementById('export-pdf');
    const exportWordBtn = document.getElementById('export-word');
    
    if (exportPdfBtn) {
        exportPdfBtn.addEventListener('click', function() {
            exportResume('pdf');
        });
    }
    
    if (exportWordBtn) {
        exportWordBtn.addEventListener('click', function() {
            exportResume('docx');
        });
    }
    
    // Initialize export options modal
    initializeExportOptionsModal();
    
    // Initialize export history
    loadExportHistory();
}

function exportResume(format) {
    const resumeId = document.getElementById('resume-id').value;
    
    // Show export options modal
    showExportOptionsModal(format, resumeId);
}

function initializeExportOptionsModal() {
    // Create modal element if it doesn't exist
    if (!document.getElementById('export-options-modal')) {
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.id = 'export-options-modal';
        modal.tabIndex = '-1';
        modal.setAttribute('aria-labelledby', 'export-options-modal-label');
        modal.setAttribute('aria-hidden', 'true');
        
        modal.innerHTML = `
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title" id="export-options-modal-label">Export Options</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                    </div>
                    <div class="modal-body">
                        <form id="export-options-form">
                            <div class="mb-3">
                                <label for="page-size" class="form-label">Page Size</label>
                                <select class="form-select" id="page-size" name="page_size">
                                    <option value="letter" selected>Letter (8.5" x 11")</option>
                                    <option value="A4">A4 (210 x 297 mm)</option>
                                </select>
                            </div>
                            
                            <div class="mb-3">
                                <label for="margin-size" class="form-label">Margin Size</label>
                                <select class="form-select" id="margin-size" name="margin_size">
                                    <option value="normal" selected>Normal (1 inch)</option>
                                    <option value="narrow">Narrow (0.5 inch)</option>
                                    <option value="wide">Wide (1.5 inch)</option>
                                </select>
                            </div>
                            
                            <div class="mb-3">
                                <label for="include-contact-info" class="form-label">Include Contact Information</label>
                                <div class="form-check">
                                    <input class="form-check-input" type="checkbox" id="include-contact-info" name="include_contact_info" checked>
                                    <label class="form-check-label" for="include-contact-info">
                                        Include email, phone, and location
                                    </label>
                                </div>
                            </div>
                            
                            <div class="mb-3">
                                <label for="include-summary" class="form-label">Include Professional Summary</label>
                                <div class="form-check">
                                    <input class="form-check-input" type="checkbox" id="include-summary" name="include_summary" checked>
                                    <label class="form-check-label" for="include-summary">
                                        Include professional summary section
                                    </label>
                                </div>
                            </div>
                            
                            <div class="mb-3">
                                <label for="include-projects" class="form-label">Include Projects</label>
                                <div class="form-check">
                                    <input class="form-check-input" type="checkbox" id="include-projects" name="include_projects" checked>
                                    <label class="form-check-label" for="include-projects">
                                        Include projects section
                                    </label>
                                </div>
                            </div>
                            
                            <div class="mb-3">
                                <label for="file-name" class="form-label">File Name</label>
                                <input type="text" class="form-control" id="file-name" name="file_name" placeholder="resume">
                                <div class="form-text">File name without extension</div>
                            </div>
                        </form>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                        <button type="button" class="btn btn-primary" id="confirm-export">
                            <i class="fas fa-download"></i> Export
                        </button>
                    </div>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
        // Initialize Bootstrap modal
        const modalElement = document.getElementById('export-options-modal');
        const bootstrapModal = new bootstrap.Modal(modalElement);
        
        // Store reference for later use
        window.exportOptionsModal = bootstrapModal;
    }
}

function showExportOptionsModal(format, resumeId) {
    const modalTitle = document.getElementById('export-options-modal-label');
    const confirmBtn = document.getElementById('confirm-export');
    
    // Update modal title based on format
    modalTitle.textContent = `Export to ${format.toUpperCase()}`;
    
    // Set data attributes on confirm button
    confirmBtn.dataset.format = format;
    confirmBtn.dataset.resumeId = resumeId;
    
    // Add event listener to confirm button
    confirmBtn.onclick = function() {
        const options = getExportOptions();
        processExport(this.dataset.resumeId, this.dataset.format, options);
        window.exportOptionsModal.hide();
    };
    
    // Show modal
    window.exportOptionsModal.show();
}

function getExportOptions() {
    const form = document.getElementById('export-options-form');
    const formData = new FormData(form);
    
    const options = {
        page_size: formData.get('page_size'),
        margin_size: formData.get('margin_size'),
        include_contact_info: formData.get('include_contact_info') === 'on',
        include_summary: formData.get('include_summary') === 'on',
        include_projects: formData.get('include_projects') === 'on',
        file_name: formData.get('file_name') || 'resume'
    };
    
    return options;
}

function processExport(resumeId, format, options) {
    // Show loading notification
    showLoadingNotification(`Generating ${format.toUpperCase()} export...`);
    
    // Make API call to generate export
    const apiUrl = format === 'pdf' ? '/api/export/pdf/' : '/api/export/word/';
    
    fetch(apiUrl, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        },
        credentials: 'same-origin',
        body: JSON.stringify({
            resume_id: resumeId,
            options: options
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Show success notification
            showNotification(`${format.toUpperCase()} export generated successfully`, 'success');
            
            // Add to export history
            addToExportHistory({
                id: data.export_id,
                format: format,
                file_name: options.file_name,
                download_url: data.download_url,
                created_at: new Date().toISOString(),
                file_size: data.file_size,
                expires_at: data.expires_at
            });
            
            // Start download
            downloadFile(data.download_url, `${options.file_name}.${format}`);
        } else {
            showNotification('Failed to generate export: ' + data.error.message, 'error');
        }
    })
    .catch(error => {
        console.error('Error generating export:', error);
        showNotification('An error occurred while generating the export', 'error');
    });
}

function downloadFile(url, filename) {
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
}

function loadExportHistory() {
    const historyContainer = document.getElementById('export-history');
    if (!historyContainer) return;
    
    // Fetch export history
    fetch('/api/exports/history/', {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
        },
        credentials: 'same-origin'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            renderExportHistory(data.exports);
        }
    })
    .catch(error => {
        console.error('Error loading export history:', error);
    });
}

function renderExportHistory(exports) {
    const historyContainer = document.getElementById('export-history');
    
    if (exports.length === 0) {
        historyContainer.innerHTML = '<p class="text-muted">No export history available.</p>';
        return;
    }
    
    let html = '<div class="list-group">';
    
    exports.forEach(exp => {
        const createdDate = new Date(exp.created_at).toLocaleString();
        const expiresDate = new Date(exp.expires_at).toLocaleString();
        const fileSize = formatFileSize(exp.file_size);
        const isExpired = new Date() > new Date(exp.expires_at);
        
        html += `
            <div class="list-group-item ${isExpired ? 'disabled' : ''}">
                <div class="d-flex w-100 justify-content-between">
                    <h6 class="mb-1">
                        <i class="fas fa-file-${exp.format === 'pdf' ? 'pdf' : 'alt'}"></i>
                        ${exp.file_name}.${exp.format}
                    </h6>
                    <small>${createdDate}</small>
                </div>
                <div class="d-flex w-100 justify-content-between">
                    <p class="mb-1">${fileSize}</p>
                    <small>Expires: ${expiresDate}</small>
                </div>
                <div class="d-flex justify-content-between align-items-center mt-2">
                    <div>
                        <span class="badge bg-${exp.format === 'pdf' ? 'danger' : 'primary'}">${exp.format.toUpperCase()}</span>
                        ${isExpired ? '<span class="badge bg-secondary ms-1">Expired</span>' : ''}
                    </div>
                    <div>
                        ${!isExpired ? `
                            <button class="btn btn-sm btn-outline-primary download-export" data-url="${exp.download_url}" data-filename="${exp.file_name}.${exp.format}">
                                <i class="fas fa-download"></i> Download
                            </button>
                            <button class="btn btn-sm btn-outline-danger delete-export" data-id="${exp.id}">
                                <i class="fas fa-trash"></i>
                            </button>
                        ` : ''}
                    </div>
                </div>
            </div>
        `;
    });
    
    html += '</div>';
    historyContainer.innerHTML = html;
    
    // Add event listeners to download and delete buttons
    document.querySelectorAll('.download-export').forEach(btn => {
        btn.addEventListener('click', function() {
            const url = this.dataset.url;
            const filename = this.dataset.filename;
            downloadFile(url, filename);
        });
    });
    
    document.querySelectorAll('.delete-export').forEach(btn => {
        btn.addEventListener('click', function() {
            const exportId = this.dataset.id;
            deleteExport(exportId, this.closest('.list-group-item'));
        });
    });
}

function addToExportHistory(exportItem) {
    const historyContainer = document.getElementById('export-history');
    if (!historyContainer) return;
    
    // If this is the first export, clear the "no history" message
    if (historyContainer.textContent.includes('No export history available')) {
        historyContainer.innerHTML = '<div class="list-group"></div>';
    }
    
    // Create new export item
    const listGroup = historyContainer.querySelector('.list-group');
    const createdDate = new Date(exportItem.created_at).toLocaleString();
    const expiresDate = new Date(exportItem.expires_at).toLocaleString();
    const fileSize = formatFileSize(exportItem.file_size);
    
    const itemHtml = `
        <div class="list-group-item">
            <div class="d-flex w-100 justify-content-between">
                <h6 class="mb-1">
                    <i class="fas fa-file-${exportItem.format === 'pdf' ? 'pdf' : 'alt'}"></i>
                    ${exportItem.file_name}.${exportItem.format}
                </h6>
                <small>${createdDate}</small>
            </div>
            <div class="d-flex w-100 justify-content-between">
                <p class="mb-1">${fileSize}</p>
                <small>Expires: ${expiresDate}</small>
            </div>
            <div class="d-flex justify-content-between align-items-center mt-2">
                <div>
                    <span class="badge bg-${exportItem.format === 'pdf' ? 'danger' : 'primary'}">${exportItem.format.toUpperCase()}</span>
                </div>
                <div>
                    <button class="btn btn-sm btn-outline-primary download-export" data-url="${exportItem.download_url}" data-filename="${exportItem.file_name}.${exportItem.format}">
                        <i class="fas fa-download"></i> Download
                    </button>
                    <button class="btn btn-sm btn-outline-danger delete-export" data-id="${exportItem.id}">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        </div>
    `;
    
    // Add to the beginning of the list
    listGroup.insertAdjacentHTML('afterbegin', itemHtml);
    
    // Add event listeners to the new buttons
    const newItem = listGroup.firstElementChild;
    newItem.querySelector('.download-export').addEventListener('click', function() {
        const url = this.dataset.url;
        const filename = this.dataset.filename;
        downloadFile(url, filename);
    });
    
    newItem.querySelector('.delete-export').addEventListener('click', function() {
        const exportId = this.dataset.id;
        deleteExport(exportId, newItem);
    });
}

function deleteExport(exportId, element) {
    if (!confirm('Are you sure you want to delete this export?')) {
        return;
    }
    
    // Show loading state
    element.style.opacity = '0.5';
    
    // Make API call to delete export
    fetch(`/api/exports/${exportId}/`, {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        },
        credentials: 'same-origin'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Remove element from DOM
            element.remove();
            showNotification('Export deleted successfully', 'success');
        } else {
            showNotification('Failed to delete export: ' + data.error.message, 'error');
            element.style.opacity = '1';
        }
    })
    .catch(error => {
        console.error('Error deleting export:', error);
        showNotification('An error occurred while deleting the export', 'error');
        element.style.opacity = '1';
    });
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function showLoadingNotification(message) {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = 'notification info loading';
    notification.innerHTML = `
        <div class="spinner-border spinner-border-sm me-2" role="status">
            <span class="visually-hidden">Loading...</span>
        </div>
        ${message}
    `;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Show notification
    setTimeout(() => {
        notification.classList.add('show');
    }, 10);
    
    // Store reference for later removal
    window.loadingNotification = notification;
}

function showNotification(message, type = 'info') {
    // Remove loading notification if it exists
    if (window.loadingNotification) {
        window.loadingNotification.classList.remove('show');
        setTimeout(() => {
            document.body.removeChild(window.loadingNotification);
            window.loadingNotification = null;
        }, 300);
    }
    
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Show notification
    setTimeout(() => {
        notification.classList.add('show');
    }, 10);
    
    // Hide after 3 seconds
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

function getCsrfToken() {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.startsWith('csrftoken=')) {
            return cookie.substring('csrftoken='.length);
        }
    }
    return '';
}