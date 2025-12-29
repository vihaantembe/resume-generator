/**
 * Chat functionality for Resume Generator
 */

document.addEventListener('DOMContentLoaded', function() {
    // Get conversation data
    const conversationData = document.getElementById('conversation-data');
    if (!conversationData) return;
    
    const conversationId = conversationData.dataset.id;
    const resumeId = conversationData.dataset.resumeId;
    
    // Initialize chat
    initChat(conversationId, resumeId);
});

/**
 * Initialize chat functionality
 */
function initChat(conversationId, resumeId) {
    const messageInput = document.getElementById('message-input');
    const sendButton = document.getElementById('send-btn');
    const charCount = document.getElementById('char-count');
    const chatMessages = document.getElementById('chat-messages');
    const typingIndicator = document.getElementById('typing-indicator');
    
    // Initialize event listeners
    sendButton.addEventListener('click', () => sendMessage(conversationId));
    messageInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage(conversationId);
        }
    });
    
    // Update character count
    messageInput.addEventListener('input', () => {
        const length = messageInput.value.length;
        charCount.textContent = `${length}/1000`;
        
        if (length > 900) {
            charCount.style.color = '#dc3545';
        } else {
            charCount.style.color = '#6c757d';
        }
    });
    
    // Initialize quick action buttons
    initQuickActions(resumeId);
    
    // Initialize modals
    initModals(resumeId);
    
    // Scroll to bottom of messages
    scrollToBottom();
    
    // Update progress indicator
    updateProgressIndicator();
}

/**
 * Send message to chat
 */
async function sendMessage(conversationId) {
    const messageInput = document.getElementById('message-input');
    const message = messageInput.value.trim();
    
    if (!message) return;
    
    // Clear input
    messageInput.value = '';
    document.getElementById('char-count').textContent = '0/1000';
    
    // Add user message to UI
    addMessageToUI('user', message);
    
    // Show typing indicator
    showTypingIndicator();
    
    try {
        // Send message to server
        const response = await makeApiRequest('/api/chat/message/', {
            method: 'POST',
            body: JSON.stringify({
                conversation_id: conversationId,
                message: message
            })
        });
        
        if (response.success) {
            // Add bot response to UI
            addMessageToUI('bot', response.message.content);
            
            // Update progress
            updateProgressIndicator();
            
            // Update conversation step
            updateConversationStep(response.current_step);
            
            // Update resume data if provided
            if (response.resume_update) {
                updateResumeData(response.resume_update);
            }
        } else {
            showNotification(response.error?.message || 'Failed to send message', 'error');
        }
    } catch (error) {
        console.error('Error sending message:', error);
        showNotification('Failed to send message. Please try again.', 'error');
    } finally {
        // Hide typing indicator
        hideTypingIndicator();
    }
}

/**
 * Add message to UI
 */
function addMessageToUI(type, content) {
    const chatMessages = document.getElementById('chat-messages');
    
    const messageElement = document.createElement('div');
    messageElement.className = `message ${type}`;
    
    const now = new Date();
    const timeString = now.getHours().toString().padStart(2, '0') + ':' + 
                        now.getMinutes().toString().padStart(2, '0');
    
    messageElement.innerHTML = `
        <div class="message-content">
            ${escapeHtml(content)}
        </div>
        <div class="message-time">
            ${timeString}
        </div>
    `;
    
    chatMessages.appendChild(messageElement);
    scrollToBottom();
}

/**
 * Show typing indicator
 */
function showTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    indicator.style.display = 'inline';
    scrollToBottom();
}

/**
 * Hide typing indicator
 */
function hideTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    indicator.style.display = 'none';
}

/**
 * Scroll to bottom of chat messages
 */
function scrollToBottom() {
    const chatMessages = document.getElementById('chat-messages');
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * Update progress indicator
 */
function updateProgressIndicator() {
    const progressFill = document.getElementById('progress-fill');
    const progressText = document.getElementById('progress-text');
    
    // Get current step from conversation
    const messages = document.querySelectorAll('.message.bot');
    const stepCount = messages.length;
    
    // Calculate progress (simplified)
    const maxSteps = 15; // Approximate total steps
    const progress = Math.min((stepCount / maxSteps) * 100, 100);
    
    progressFill.style.width = `${progress}%`;
    
    // Update text based on progress
    if (progress < 20) {
        progressText.textContent = 'Getting started...';
    } else if (progress < 40) {
        progressText.textContent = 'Collecting information...';
    } else if (progress < 60) {
        progressText.textContent = 'Building your resume...';
    } else if (progress < 80) {
        progressText.textContent = 'Almost there...';
    } else {
        progressText.textContent = 'Resume ready!';
    }
}

/**
 * Update conversation step
 */
function updateConversationStep(currentStep) {
    // This could be used to update UI based on current step
    console.log('Current step:', currentStep);
}

/**
 * Update resume data
 */
function updateResumeData(resumeUpdate) {
    // This could be used to update a live preview
    console.log('Resume updated:', resumeUpdate);
}

/**
 * Initialize quick action buttons
 */
function initQuickActions(resumeId) {
    // Preview button
    const previewBtn = document.getElementById('preview-btn');
    if (previewBtn) {
        previewBtn.addEventListener('click', () => {
            loadResumePreview(resumeId);
            showModal('preview-modal');
        });
    }
    
    // Suggestions button
    const suggestionsBtn = document.getElementById('suggestions-btn');
    if (suggestionsBtn) {
        suggestionsBtn.addEventListener('click', () => {
            loadSuggestions(resumeId);
            showModal('suggestions-modal');
        });
    }
    
    // Export button
    const exportBtn = document.getElementById('export-btn');
    if (exportBtn) {
        exportBtn.addEventListener('click', () => {
            showModal('export-modal');
        });
    }
}

/**
 * Initialize modals
 */
function initModals(resumeId) {
    // Preview modal
    const closePreview = document.getElementById('close-preview');
    if (closePreview) {
        closePreview.addEventListener('click', () => hideModal('preview-modal'));
    }
    
    const changeTemplateBtn = document.getElementById('change-template-btn');
    if (changeTemplateBtn) {
        changeTemplateBtn.addEventListener('click', () => {
            hideModal('preview-modal');
            loadTemplates(resumeId);
            showModal('template-modal');
        });
    }
    
    const exportPdfBtn = document.getElementById('export-pdf-btn');
    if (exportPdfBtn) {
        exportPdfBtn.addEventListener('click', () => {
            exportResume(resumeId, 'pdf');
        });
    }
    
    const exportWordBtn = document.getElementById('export-word-btn');
    if (exportWordBtn) {
        exportWordBtn.addEventListener('click', () => {
            exportResume(resumeId, 'word');
        });
    }
    
    // Suggestions modal
    const closeSuggestions = document.getElementById('close-suggestions');
    if (closeSuggestions) {
        closeSuggestions.addEventListener('click', () => hideModal('suggestions-modal'));
    }
    
    const applyAllBtn = document.getElementById('apply-all-btn');
    if (applyAllBtn) {
        applyAllBtn.addEventListener('click', () => {
            applyAllSuggestions();
        });
    }
    
    const refreshSuggestionsBtn = document.getElementById('refresh-suggestions-btn');
    if (refreshSuggestionsBtn) {
        refreshSuggestionsBtn.addEventListener('click', () => {
            loadSuggestions(resumeId);
        });
    }
    
    // Export modal
    const closeExport = document.getElementById('close-export');
    if (closeExport) {
        closeExport.addEventListener('click', () => hideModal('export-modal'));
    }
    
    const downloadExportBtn = document.getElementById('download-export-btn');
    if (downloadExportBtn) {
        downloadExportBtn.addEventListener('click', () => {
            downloadExport(resumeId);
        });
    }
    
    // Template modal
    const closeTemplate = document.getElementById('close-template');
    if (closeTemplate) {
        closeTemplate.addEventListener('click', () => hideModal('template-modal'));
    }
    
    const applyTemplateBtn = document.getElementById('apply-template-btn');
    if (applyTemplateBtn) {
        applyTemplateBtn.addEventListener('click', () => {
            applySelectedTemplate(resumeId);
        });
    }
    
    // Close modals when clicking outside
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.style.display = 'none';
                document.body.style.overflow = 'auto';
            }
        });
    });
}

/**
 * Load resume preview
 */
async function loadResumePreview(resumeId) {
    const previewContent = document.getElementById('resume-preview-content');
    previewContent.innerHTML = '<div class="loading-spinner"><i class="fas fa-spinner fa-spin"></i> Loading preview...</div>';
    
    try {
        const response = await makeApiRequest(`/api/resume/${resumeId}/preview/`);
        if (response.success) {
            previewContent.innerHTML = response.html;
        } else {
            previewContent.innerHTML = '<p>Failed to load preview</p>';
        }
    } catch (error) {
        console.error('Error loading preview:', error);
        previewContent.innerHTML = '<p>Failed to load preview</p>';
    }
}

/**
 * Load suggestions
 */
async function loadSuggestions(resumeId) {
    const suggestionsList = document.getElementById('suggestions-list');
    suggestionsList.innerHTML = '<div class="loading-spinner"><i class="fas fa-spinner fa-spin"></i> Generating suggestions...</div>';
    
    try {
        const response = await makeApiRequest('/api/suggestions/generate/', {
            method: 'POST',
            body: JSON.stringify({
                resume_id: resumeId,
                sections: ['summary', 'experience'],
                focus_areas: ['action_verbs', 'quantification', 'keywords']
            })
        });
        
        if (response.success) {
            displaySuggestions(response.suggestions);
        } else {
            suggestionsList.innerHTML = '<p>Failed to load suggestions</p>';
        }
    } catch (error) {
        console.error('Error loading suggestions:', error);
        suggestionsList.innerHTML = '<p>Failed to load suggestions</p>';
    }
}

/**
 * Display suggestions
 */
function displaySuggestions(suggestions) {
    const suggestionsList = document.getElementById('suggestions-list');
    
    if (!suggestions || suggestions.length === 0) {
        suggestionsList.innerHTML = '<p>No suggestions available</p>';
        return;
    }
    
    let html = '';
    suggestions.forEach((suggestion, index) => {
        html += `
            <div class="suggestion-item" data-id="${suggestion.id}">
                <div class="suggestion-header">
                    <span class="suggestion-type">${suggestion.suggestion_type}</span>
                    <span class="suggestion-confidence">Confidence: ${Math.round(suggestion.confidence_score * 100)}%</span>
                </div>
                <div class="suggestion-text">
                    <div class="suggestion-original">Original: ${escapeHtml(suggestion.original_text)}</div>
                    <div class="suggestion-improved">Suggested: ${escapeHtml(suggestion.suggested_text)}</div>
                </div>
                <div class="suggestion-explanation">${escapeHtml(suggestion.explanation)}</div>
                <div class="suggestion-actions">
                    <button class="btn btn-sm btn-primary apply-suggestion" data-id="${suggestion.id}">
                        <i class="fas fa-check"></i> Apply
                    </button>
                    <button class="btn btn-sm btn-secondary dismiss-suggestion" data-id="${suggestion.id}">
                        <i class="fas fa-times"></i> Dismiss
                    </button>
                </div>
            </div>
        `;
    });
    
    suggestionsList.innerHTML = html;
    
    // Add event listeners to suggestion buttons
    suggestionsList.querySelectorAll('.apply-suggestion').forEach(button => {
        button.addEventListener('click', () => {
            applySuggestion(button.dataset.id);
        });
    });
    
    suggestionsList.querySelectorAll('.dismiss-suggestion').forEach(button => {
        button.addEventListener('click', () => {
            const suggestionItem = button.closest('.suggestion-item');
            suggestionItem.style.opacity = '0.5';
            button.disabled = true;
            button.innerHTML = '<i class="fas fa-check"></i> Dismissed';
        });
    });
}

/**
 * Apply suggestion
 */
async function applySuggestion(suggestionId) {
    try {
        const response = await makeApiRequest(`/api/suggestions/${suggestionId}/apply/`, {
            method: 'PUT'
        });
        
        if (response.success) {
            showNotification('Suggestion applied successfully', 'success');
            
            // Update the suggestion UI
            const suggestionItem = document.querySelector(`[data-id="${suggestionId}"]`);
            if (suggestionItem) {
                suggestionItem.style.opacity = '0.5';
                const applyButton = suggestionItem.querySelector('.apply-suggestion');
                applyButton.disabled = true;
                applyButton.innerHTML = '<i class="fas fa-check"></i> Applied';
            }
        } else {
            showNotification(response.error?.message || 'Failed to apply suggestion', 'error');
        }
    } catch (error) {
        console.error('Error applying suggestion:', error);
        showNotification('Failed to apply suggestion', 'error');
    }
}

/**
 * Apply all suggestions
 */
async function applyAllSuggestions() {
    const applyButtons = document.querySelectorAll('.apply-suggestion:not(:disabled)');
    
    for (const button of applyButtons) {
        const suggestionId = button.dataset.id;
        await applySuggestion(suggestionId);
    }
}

/**
 * Load templates
 */
async function loadTemplates(resumeId) {
    const templateList = document.getElementById('template-list');
    templateList.innerHTML = '<div class="loading-spinner"><i class="fas fa-spinner fa-spin"></i> Loading templates...</div>';
    
    try {
        const response = await makeApiRequest('/api/templates/');
        
        if (response.success) {
            displayTemplates(response.templates);
        } else {
            templateList.innerHTML = '<p>Failed to load templates</p>';
        }
    } catch (error) {
        console.error('Error loading templates:', error);
        templateList.innerHTML = '<p>Failed to load templates</p>';
    }
}

/**
 * Display templates
 */
function displayTemplates(templates) {
    const templateList = document.getElementById('template-list');
    
    if (!templates || templates.length === 0) {
        templateList.innerHTML = '<p>No templates available</p>';
        return;
    }
    
    let html = '';
    templates.forEach(template => {
        html += `
            <div class="template-item" data-id="${template.id}">
                <div class="template-thumbnail">
                    <i class="fas fa-file-alt"></i>
                </div>
                <div class="template-name">${escapeHtml(template.name)}</div>
                <div class="template-description">${escapeHtml(template.description)}</div>
            </div>
        `;
    });
    
    templateList.innerHTML = html;
    
    // Add click event to template items
    templateList.querySelectorAll('.template-item').forEach(item => {
        item.addEventListener('click', () => {
            // Remove previous selection
            templateList.querySelectorAll('.template-item').forEach(i => {
                i.classList.remove('selected');
            });
            
            // Add selection to clicked item
            item.classList.add('selected');
        });
    });
    
    // Select first template by default
    const firstTemplate = templateList.querySelector('.template-item');
    if (firstTemplate) {
        firstTemplate.classList.add('selected');
    }
}

/**
 * Apply selected template
 */
async function applySelectedTemplate(resumeId) {
    const selectedTemplate = document.querySelector('.template-item.selected');
    if (!selectedTemplate) {
        showNotification('Please select a template', 'warning');
        return;
    }
    
    const templateId = selectedTemplate.dataset.id;
    
    try {
        const response = await makeApiRequest(`/api/resume/${resumeId}/apply-template/`, {
            method: 'POST',
            body: JSON.stringify({
                template_id: templateId
            })
        });
        
        if (response.success) {
            showNotification('Template applied successfully', 'success');
            hideModal('template-modal');
            // Reload preview if modal is open
            if (document.getElementById('preview-modal').style.display === 'flex') {
                loadResumePreview(resumeId);
            }
        } else {
            showNotification(response.error?.message || 'Failed to apply template', 'error');
        }
    } catch (error) {
        console.error('Error applying template:', error);
        showNotification('Failed to apply template', 'error');
    }
}

/**
 * Export resume
 */
async function exportResume(resumeId, format) {
    const options = {
        include_photo: document.getElementById('include-photo').checked,
        include_contact: document.getElementById('include-contact').checked,
        page_size: document.querySelector('input[name="page_size"]:checked')?.value || 'A4'
    };
    
    showLoading('Generating export...');
    
    try {
        const response = await makeApiRequest(`/api/export/${format}/`, {
            method: 'POST',
            body: JSON.stringify({
                resume_id: resumeId,
                options: options
            })
        });
        
        if (response.success) {
            // Download the file
            const link = document.createElement('a');
            link.href = response.download_url;
            link.download = `resume.${format}`;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            
            hideModal('export-modal');
            showNotification('Export generated successfully', 'success');
        } else {
            showNotification(response.error?.message || 'Failed to export resume', 'error');
        }
    } catch (error) {
        console.error('Error exporting resume:', error);
        showNotification('Failed to export resume', 'error');
    } finally {
        hideLoading();
    }
}

/**
 * Download export
 */
async function downloadExport(resumeId) {
    const format = document.querySelector('input[name="export-format"]:checked').value;
    await exportResume(resumeId, format);
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}