/**
 * Campus Jobs Board - Custom JavaScript
 */

// CSRF token handling
function getCSRFToken() {
    const name = 'csrftoken';
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// AJAX helper functions
const api = {
    // Generic fetch wrapper with CSRF token
    fetch: async (url, options = {}) => {
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken(),
            },
            credentials: 'same-origin',
        };
        
        const finalOptions = { ...defaultOptions, ...options };
        
        try {
            const response = await fetch(url, finalOptions);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            // Try to parse JSON, fallback to text
            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                return await response.json();
            } else {
                return await response.text();
            }
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    },
    
    // GET request
    get: (url) => api.fetch(url),
    
    // POST request
    post: (url, data) => api.fetch(url, {
        method: 'POST',
        body: JSON.stringify(data),
    }),
    
    // PUT request
    put: (url, data) => api.fetch(url, {
        method: 'PUT',
        body: JSON.stringify(data),
    }),
    
    // DELETE request
    delete: (url) => api.fetch(url, {
        method: 'DELETE',
    }),
};

// Bookmark functionality
const bookmarkManager = {
    toggle: async (jobId, button) => {
        try {
            button.classList.add('loading');
            
            const isBookmarked = button.classList.contains('bookmarked');
            const url = `/api/jobs/${jobId}/bookmark`;
            
            if (isBookmarked) {
                await api.delete(url);
                button.classList.remove('bookmarked');
                button.innerHTML = '♡';
            } else {
                await api.post(url);
                button.classList.add('bookmarked');
                button.innerHTML = '♥';
            }
            
            // Update bookmark count if it exists
            const countElement = button.parentNode.querySelector('.bookmark-count');
            if (countElement) {
                const currentCount = parseInt(countElement.textContent) || 0;
                countElement.textContent = isBookmarked ? currentCount - 1 : currentCount + 1;
            }
            
        } catch (error) {
            console.error('Bookmark toggle failed:', error);
            showToast('Failed to update bookmark', 'error');
        } finally {
            button.classList.remove('loading');
        }
    },
};

// Location autocomplete
const locationAutocomplete = {
    init: (inputElement, suggestionsContainer, onSelect) => {
        let debounceTimer;
        
        inputElement.addEventListener('input', (e) => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => {
                const query = e.target.value.trim();
                if (query.length >= 3) {
                    locationAutocomplete.search(query, suggestionsContainer, onSelect);
                } else {
                    suggestionsContainer.innerHTML = '';
                }
            }, 250);
        });
        
        // Hide suggestions when clicking outside
        document.addEventListener('click', (e) => {
            if (!inputElement.contains(e.target) && !suggestionsContainer.contains(e.target)) {
                suggestionsContainer.innerHTML = '';
            }
        });
    },
    
    search: async (query, container, onSelect) => {
        try {
            const results = await api.get(`/api/locations/lookup?q=${encodeURIComponent(query)}`);
            
            if (results && results.length > 0) {
                container.innerHTML = results.map(location => `
                    <div class="location-suggestion" data-location='${JSON.stringify(location)}'>
                        ${location.display_name}
                    </div>
                `).join('');
                
                // Add click handlers
                container.querySelectorAll('.location-suggestion').forEach(suggestion => {
                    suggestion.addEventListener('click', () => {
                        const locationData = JSON.parse(suggestion.dataset.location);
                        onSelect(locationData);
                        container.innerHTML = '';
                    });
                });
            } else {
                container.innerHTML = '<div class="location-suggestion text-muted">No locations found</div>';
            }
        } catch (error) {
            console.error('Location search failed:', error);
            container.innerHTML = '<div class="location-suggestion text-danger">Search failed</div>';
        }
    },
};

// Toast notifications
const toastManager = {
    show: (message, type = 'info', duration = 5000) => {
        // Remove existing toasts
        const existingToasts = document.querySelectorAll('.toast-container');
        existingToasts.forEach(toast => toast.remove());
        
        // Create toast container if it doesn't exist
        let container = document.querySelector('.toast-container');
        if (!container) {
            container = document.createElement('div');
            container.className = 'toast-container position-fixed top-0 end-0 p-3';
            container.style.zIndex = '9999';
            document.body.appendChild(container);
        }
        
        // Create toast
        const toast = document.createElement('div');
        toast.className = `toast align-items-center text-white bg-${type} border-0`;
        toast.setAttribute('role', 'alert');
        toast.setAttribute('aria-live', 'assertive');
        toast.setAttribute('aria-atomic', 'true');
        
        toast.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        `;
        
        container.appendChild(toast);
        
        // Show toast
        const bsToast = new bootstrap.Toast(toast);
        bsToast.show();
        
        // Auto-hide
        setTimeout(() => {
            bsToast.hide();
        }, duration);
    },
};

// Utility function to show toasts
function showToast(message, type = 'info') {
    toastManager.show(message, type);
}

// Form validation helpers
const formValidation = {
    validateRequired: (fields) => {
        let isValid = true;
        fields.forEach(field => {
            if (!field.value.trim()) {
                field.classList.add('is-invalid');
                isValid = false;
            } else {
                field.classList.remove('is-invalid');
            }
        });
        return isValid;
    },
    
    validateFile: (fileInput, maxSize = 5 * 1024 * 1024, allowedTypes = ['application/pdf']) => {
        const file = fileInput.files[0];
        if (!file) return true;
        
        if (file.size > maxSize) {
            showToast('File size must be under 5MB', 'error');
            return false;
        }
        
        if (!allowedTypes.includes(file.type)) {
            showToast('Only PDF files are allowed', 'error');
            return false;
        }
        
        return true;
    },
};

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    // Global error handler for AJAX requests
    window.addEventListener('error', (e) => {
        if (e.target.tagName === 'IMG') {
            e.target.style.display = 'none';
        }
    });
});

// Export for use in other scripts
window.campusJobs = {
    api,
    bookmarkManager,
    locationAutocomplete,
    toastManager,
    formValidation,
    showToast,
};
