/**
 * JavaScript for template selection and preview functionality.
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize template functionality
    initializeTemplates();
});

function initializeTemplates() {
    // Get all template elements
    const templateElements = document.querySelectorAll('.template-item');
    
    templateElements.forEach(element => {
        // Add event listeners for template selection
        const selectBtn = element.querySelector('.select-template');
        const previewBtn = element.querySelector('.preview-template');
        
        if (selectBtn) {
            selectBtn.addEventListener('click', function() {
                selectTemplate(element);
            });
        }
        
        if (previewBtn) {
            previewBtn.addEventListener('click', function() {
                previewTemplate(element);
            });
        }
    });
    
    // Add event listener for template filter
    const filterInput = document.getElementById('template-filter');
    if (filterInput) {
        filterInput.addEventListener('input', filterTemplates);
    }
    
    // Add event listeners for category filters
    const categoryFilters = document.querySelectorAll('.category-filter');
    categoryFilters.forEach(filter => {
        filter.addEventListener('change', filterTemplates);
    });
    
    // Initialize template preview modal
    initializePreviewModal();
}

function selectTemplate(element) {
    const templateId = element.dataset.templateId;
    const resumeId = document.getElementById('resume-id').value;
    
    // Show loading state
    showLoading(element);
    
    // Make API call to apply template
    fetch(`/resumes/${resumeId}/apply-template/${templateId}/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        },
        credentials: 'same-origin'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update UI to show template selected
            document.querySelectorAll('.template-item').forEach(item => {
                item.classList.remove('selected');
            });
            element.classList.add('selected');
            
            // Update preview if on preview page
            updateResumePreview(data.template);
            
            // Show success message
            showNotification('Template applied successfully', 'success');
            
            // Update select button text
            const selectBtn = element.querySelector('.select-template');
            selectBtn.textContent = 'Selected';
            selectBtn.classList.remove('btn-primary');
            selectBtn.classList.add('btn-success');
        } else {
            showNotification('Failed to apply template: ' + data.error.message, 'error');
        }
    })
    .catch(error => {
        console.error('Error applying template:', error);
        showNotification('An error occurred while applying the template', 'error');
    })
    .finally(() => {
        hideLoading(element);
    });
}

function previewTemplate(element) {
    const templateId = element.dataset.templateId;
    
    // Show loading state
    const previewBtn = element.querySelector('.preview-template');
    const originalText = previewBtn.innerHTML;
    previewBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    previewBtn.disabled = true;
    
    // Fetch template details
    fetch(`/api/templates/${templateId}/`, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
        },
        credentials: 'same-origin'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Show preview modal
            showPreviewModal(data.template);
        } else {
            showNotification('Failed to load template preview: ' + data.error.message, 'error');
        }
    })
    .catch(error => {
        console.error('Error loading template preview:', error);
        showNotification('An error occurred while loading the template preview', 'error');
    })
    .finally(() => {
        // Restore button state
        previewBtn.innerHTML = originalText;
        previewBtn.disabled = false;
    });
}

function filterTemplates() {
    const filterText = document.getElementById('template-filter').value.toLowerCase();
    const selectedCategories = Array.from(document.querySelectorAll('.category-filter:checked'))
        .map(cb => cb.value);
    
    document.querySelectorAll('.template-item').forEach(item => {
        const templateName = item.dataset.templateName.toLowerCase();
        const templateDescription = item.dataset.templateDescription.toLowerCase();
        const templateCategory = item.dataset.templateCategory;
        
        // Check if template matches filter text
        const matchesText = templateName.includes(filterText) || 
                           templateDescription.includes(filterText);
        
        // Check if template matches selected categories
        const matchesCategory = selectedCategories.length === 0 || 
                              selectedCategories.includes(templateCategory);
        
        // Show or hide template
        if (matchesText && matchesCategory) {
            item.style.display = 'block';
        } else {
            item.style.display = 'none';
        }
    });
}

function initializePreviewModal() {
    // Create modal element if it doesn't exist
    if (!document.getElementById('template-preview-modal')) {
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.id = 'template-preview-modal';
        modal.tabIndex = '-1';
        modal.setAttribute('aria-labelledby', 'template-preview-modal-label');
        modal.setAttribute('aria-hidden', 'true');
        
        modal.innerHTML = `
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title" id="template-preview-modal-label">Template Preview</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                    </div>
                    <div class="modal-body">
                        <div id="template-preview-content">
                            <!-- Template preview will be loaded here -->
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                        <button type="button" class="btn btn-primary" id="apply-template-btn">Apply Template</button>
                    </div>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
        // Initialize Bootstrap modal
        const modalElement = document.getElementById('template-preview-modal');
        const bootstrapModal = new bootstrap.Modal(modalElement);
        
        // Store reference for later use
        window.templatePreviewModal = bootstrapModal;
        
        // Add event listener for apply button
        document.getElementById('apply-template-btn').addEventListener('click', function() {
            const templateId = this.dataset.templateId;
            const templateElement = document.querySelector(`[data-template-id="${templateId}"]`);
            if (templateElement) {
                selectTemplate(templateElement);
                window.templatePreviewModal.hide();
            }
        });
    }
}

function showPreviewModal(template) {
    const previewContent = document.getElementById('template-preview-content');
    const applyBtn = document.getElementById('apply-template-btn');
    
    // Set template ID on apply button
    applyBtn.dataset.templateId = template.id;
    
    // Generate preview HTML
    const previewHtml = generateTemplatePreview(template);
    previewContent.innerHTML = previewHtml;
    
    // Show modal
    window.templatePreviewModal.show();
}

function generateTemplatePreview(template) {
    // Create a sample resume data for preview
    const sampleData = {
        personal_info: {
            name: 'John Doe',
            email: 'john.doe@example.com',
            phone: '(555) 123-4567',
            location: 'New York, NY'
        },
        summary: 'Experienced software developer with a passion for creating innovative solutions.',
        experience: [
            {
                position: 'Senior Software Engineer',
                company: 'Tech Company',
                duration: '2020-Present',
                description: 'Developed and maintained web applications using modern technologies.'
            }
        ],
        education: [
            {
                degree: 'Bachelor of Science in Computer Science',
                institution: 'University Name',
                duration: '2016-2020'
            }
        ],
        skills: ['JavaScript', 'Python', 'React', 'Django'],
        projects: [
            {
                name: 'Sample Project',
                description: 'A web application that demonstrates various skills.'
            }
        ]
    };
    
    // Process template HTML with sample data
    let html = template.html_structure;
    
    // Replace placeholders with sample data
    html = html.replace(/\{\{ title \}\}/g, 'Sample Resume');
    html = html.replace(/\{\{ personal_info\.name \}\}/g, sampleData.personal_info.name);
    html = html.replace(/\{\{ personal_info\.email \}\}/g, sampleData.personal_info.email);
    html = html.replace(/\{\{ personal_info\.phone \}\}/g, sampleData.personal_info.phone);
    html = html.replace(/\{\{ personal_info\.location \}\}/g, sampleData.personal_info.location);
    html = html.replace(/\{\{ summary \}\}/g, sampleData.summary);
    
    // Handle template loops and conditionals (simplified)
    html = processTemplateLoops(html, sampleData);
    
    // Wrap with template CSS
    return `
        <div class="template-preview-container">
            <style>
                ${template.css_styles}
                .template-preview-container {
                    max-height: 500px;
                    overflow: auto;
                    border: 1px solid #ddd;
                    padding: 20px;
                    background-color: white;
                }
            </style>
            ${html}
        </div>
    `;
}

function processTemplateLoops(html, data) {
    // Simple processing of template loops (for demonstration)
    // In a production app, you'd use a proper template engine
    
    // Process experience loop
    if (data.experience && data.experience.length > 0) {
        let experienceHtml = '';
        data.experience.forEach(exp => {
            let itemHtml = html.match(/\{% for exp in experience %\}(.*?)\{% endfor %\}/s)?.[1] || '';
            itemHtml = itemHtml.replace(/\{\{ exp\.position \}\}/g, exp.position);
            itemHtml = itemHtml.replace(/\{\{ exp\.company \}\}/g, exp.company);
            itemHtml = itemHtml.replace(/\{\{ exp\.duration \}\}/g, exp.duration);
            itemHtml = itemHtml.replace(/\{\{ exp\.description \}\}/g, exp.description);
            experienceHtml += itemHtml;
        });
        html = html.replace(/\{% for exp in experience %\}.*?\{% endfor %\}/s, experienceHtml);
    }
    
    // Process education loop
    if (data.education && data.education.length > 0) {
        let educationHtml = '';
        data.education.forEach(edu => {
            let itemHtml = html.match(/\{% for edu in education %\}(.*?)\{% endfor %\}/s)?.[1] || '';
            itemHtml = itemHtml.replace(/\{\{ edu\.degree \}\}/g, edu.degree);
            itemHtml = itemHtml.replace(/\{\{ edu\.institution \}\}/g, edu.institution);
            itemHtml = itemHtml.replace(/\{\{ edu\.duration \}\}/g, edu.duration);
            educationHtml += itemHtml;
        });
        html = html.replace(/\{% for edu in education %\}.*?\{% endfor %\}/s, educationHtml);
    }
    
    // Process skills loop
    if (data.skills && data.skills.length > 0) {
        let skillsHtml = '';
        data.skills.forEach(skill => {
            let itemHtml = html.match(/\{% for skill in skills %\}(.*?)\{% endfor %\}/s)?.[1] || '';
            itemHtml = itemHtml.replace(/\{\{ skill \}\}/g, skill);
            skillsHtml += itemHtml;
        });
        html = html.replace(/\{% for skill in skills %\}.*?\{% endfor %\}/s, skillsHtml);
    }
    
    // Process projects loop
    if (data.projects && data.projects.length > 0) {
        let projectsHtml = '';
        data.projects.forEach(proj => {
            let itemHtml = html.match(/\{% for project in projects %\}(.*?)\{% endfor %\}/s)?.[1] || '';
            itemHtml = itemHtml.replace(/\{\{ project\.name \}\}/g, proj.name);
            itemHtml = itemHtml.replace(/\{\{ project\.description \}\}/g, proj.description);
            projectsHtml += itemHtml;
        });
        html = html.replace(/\{% for project in projects %\}.*?\{% endfor %\}/s, projectsHtml);
    }
    
    // Process conditionals (simplified)
    html = html.replace(/\{% if summary %\}(.*?)\{% endif %\}/g, data.summary ? '$1' : '');
    html = html.replace(/\{% if experience %\}(.*?)\{% endif %\}/g, data.experience?.length > 0 ? '$1' : '');
    html = html.replace(/\{% if education %\}(.*?)\{% endif %\}/g, data.education?.length > 0 ? '$1' : '');
    html = html.replace(/\{% if skills %\}(.*?)\{% endif %\}/g, data.skills?.length > 0 ? '$1' : '');
    html = html.replace(/\{% if projects %\}(.*?)\{% endif %\}/g, data.projects?.length > 0 ? '$1' : '');
    
    return html;
}

function updateResumePreview(template) {
    const previewContainer = document.getElementById('resume-preview');
    if (!previewContainer) return;
    
    // Get current resume data
    const resumeId = document.getElementById('resume-id').value;
    
    // Fetch updated resume data
    fetch(`/api/resumes/${resumeId}/preview/`, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
        },
        credentials: 'same-origin'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update preview with new template
            previewContainer.innerHTML = data.html;
        }
    })
    .catch(error => {
        console.error('Error updating resume preview:', error);
    });
}

function showLoading(element) {
    element.classList.add('loading');
}

function hideLoading(element) {
    element.classList.remove('loading');
}

function showNotification(message, type = 'info') {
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