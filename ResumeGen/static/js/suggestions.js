/**
 * JavaScript for AI-powered suggestion review and application.
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize suggestion functionality
    initializeSuggestions();
});

function initializeSuggestions() {
    // Get all suggestion elements
    const suggestionElements = document.querySelectorAll('.suggestion-item');
    
    suggestionElements.forEach(element => {
        // Add event listeners for accept/reject buttons
        const acceptBtn = element.querySelector('.accept-suggestion');
        const rejectBtn = element.querySelector('.reject-suggestion');
        const undoBtn = element.querySelector('.undo-suggestion');
        
        if (acceptBtn) {
            acceptBtn.addEventListener('click', function() {
                acceptSuggestion(element);
            });
        }
        
        if (rejectBtn) {
            rejectBtn.addEventListener('click', function() {
                rejectSuggestion(element);
            });
        }
        
        if (undoBtn) {
            undoBtn.addEventListener('click', function() {
                undoSuggestion(element);
            });
        }
    });
    
    // Add event listener for generate suggestions button
    const generateBtn = document.getElementById('generate-suggestions');
    if (generateBtn) {
        generateBtn.addEventListener('click', generateSuggestions);
    }
}

function acceptSuggestion(element) {
    const suggestionId = element.dataset.suggestionId;
    const originalText = element.querySelector('.original-text');
    const suggestedText = element.querySelector('.suggested-text');
    const resumeSection = element.dataset.resumeSection;
    
    // Show loading state
    showLoading(element);
    
    // Make API call to apply suggestion
    fetch(`/api/suggestions/${suggestionId}/apply/`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        },
        credentials: 'same-origin'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update UI to show suggestion applied
            element.classList.add('applied');
            element.classList.remove('pending');
            
            // Update the resume content
            updateResumeContent(resumeSection, suggestedText.textContent);
            
            // Show success message
            showNotification('Suggestion applied successfully', 'success');
            
            // Show undo button, hide accept/reject buttons
            const acceptBtn = element.querySelector('.accept-suggestion');
            const rejectBtn = element.querySelector('.reject-suggestion');
            const undoBtn = element.querySelector('.undo-suggestion');
            
            if (acceptBtn) acceptBtn.style.display = 'none';
            if (rejectBtn) rejectBtn.style.display = 'none';
            if (undoBtn) undoBtn.style.display = 'inline-block';
        } else {
            showNotification('Failed to apply suggestion: ' + data.error.message, 'error');
        }
    })
    .catch(error => {
        console.error('Error applying suggestion:', error);
        showNotification('An error occurred while applying the suggestion', 'error');
    })
    .finally(() => {
        hideLoading(element);
    });
}

function rejectSuggestion(element) {
    const suggestionId = element.dataset.suggestionId;
    
    // Add visual feedback
    element.classList.add('rejected');
    element.classList.remove('pending');
    
    // Hide the suggestion
    setTimeout(() => {
        element.style.display = 'none';
    }, 500);
    
    // Optionally, make API call to record rejection
    fetch(`/api/suggestions/${suggestionId}/reject/`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        },
        credentials: 'same-origin'
    })
    .catch(error => {
        console.error('Error rejecting suggestion:', error);
    });
}

function undoSuggestion(element) {
    const suggestionId = element.dataset.suggestionId;
    const originalText = element.querySelector('.original-text');
    const suggestedText = element.querySelector('.suggested-text');
    const resumeSection = element.dataset.resumeSection;
    
    // Show loading state
    showLoading(element);
    
    // Make API call to undo suggestion
    fetch(`/api/suggestions/${suggestionId}/undo/`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        },
        credentials: 'same-origin'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update UI to show suggestion undone
            element.classList.remove('applied');
            element.classList.add('pending');
            
            // Update the resume content back to original
            updateResumeContent(resumeSection, originalText.textContent);
            
            // Show success message
            showNotification('Suggestion undone successfully', 'success');
            
            // Show accept/reject buttons, hide undo button
            const acceptBtn = element.querySelector('.accept-suggestion');
            const rejectBtn = element.querySelector('.reject-suggestion');
            const undoBtn = element.querySelector('.undo-suggestion');
            
            if (acceptBtn) acceptBtn.style.display = 'inline-block';
            if (rejectBtn) rejectBtn.style.display = 'inline-block';
            if (undoBtn) undoBtn.style.display = 'none';
        } else {
            showNotification('Failed to undo suggestion: ' + data.error.message, 'error');
        }
    })
    .catch(error => {
        console.error('Error undoing suggestion:', error);
        showNotification('An error occurred while undoing the suggestion', 'error');
    })
    .finally(() => {
        hideLoading(element);
    });
}

function generateSuggestions() {
    const resumeId = document.getElementById('resume-id').value;
    const sections = getSelectedSections();
    const focusAreas = getSelectedFocusAreas();
    
    // Show loading state
    const generateBtn = document.getElementById('generate-suggestions');
    const originalText = generateBtn.textContent;
    generateBtn.textContent = 'Generating...';
    generateBtn.disabled = true;
    
    // Make API call to generate suggestions
    fetch('/api/suggestions/generate/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        },
        credentials: 'same-origin',
        body: JSON.stringify({
            resume_id: resumeId,
            sections: sections,
            focus_areas: focusAreas
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Clear existing suggestions
            const suggestionsContainer = document.getElementById('suggestions-container');
            suggestionsContainer.innerHTML = '';
            
            // Add new suggestions
            data.suggestions.forEach(suggestion => {
                const suggestionElement = createSuggestionElement(suggestion);
                suggestionsContainer.appendChild(suggestionElement);
            });
            
            // Reinitialize event listeners for new suggestions
            initializeSuggestions();
            
            showNotification(`Generated ${data.suggestions.length} suggestions`, 'success');
        } else {
            showNotification('Failed to generate suggestions: ' + data.error.message, 'error');
        }
    })
    .catch(error => {
        console.error('Error generating suggestions:', error);
        showNotification('An error occurred while generating suggestions', 'error');
    })
    .finally(() => {
        // Restore button state
        generateBtn.textContent = originalText;
        generateBtn.disabled = false;
    });
}

function createSuggestionElement(suggestion) {
    const element = document.createElement('div');
    element.className = 'suggestion-item pending';
    element.dataset.suggestionId = suggestion.id;
    element.dataset.resumeSection = suggestion.section;
    
    element.innerHTML = `
        <div class="suggestion-header">
            <h4>${suggestion.section.charAt(0).toUpperCase() + suggestion.section.slice(1)} Suggestion</h4>
            <span class="confidence-score">Confidence: ${Math.round(suggestion.confidence_score * 100)}%</span>
        </div>
        <div class="suggestion-content">
            <div class="original-text">${suggestion.original_text}</div>
            <div class="arrow">→</div>
            <div class="suggested-text">${suggestion.suggested_text}</div>
        </div>
        <div class="suggestion-explanation">${suggestion.explanation}</div>
        <div class="suggestion-actions">
            <button class="btn btn-success accept-suggestion">Accept</button>
            <button class="btn btn-danger reject-suggestion">Reject</button>
            <button class="btn btn-secondary undo-suggestion" style="display: none;">Undo</button>
        </div>
    `;
    
    return element;
}

function updateResumeContent(section, content) {
    // Find the resume section in the DOM and update it
    const sectionElement = document.querySelector(`[data-section="${section}"]`);
    if (sectionElement) {
        sectionElement.textContent = content;
    }
}

function getSelectedSections() {
    const checkboxes = document.querySelectorAll('input[name="sections"]:checked');
    return Array.from(checkboxes).map(cb => cb.value);
}

function getSelectedFocusAreas() {
    const checkboxes = document.querySelectorAll('input[name="focus_areas"]:checked');
    return Array.from(checkboxes).map(cb => cb.value);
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