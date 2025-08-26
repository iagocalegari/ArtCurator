// Art Collection Manager - Main JavaScript
// Enhanced interactivity and user experience features

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initializeImagePreviews();
    initializeFormValidation();
    initializeSearchEnhancements();
    initializeTooltips();
    initializeKeyboardNavigation();
    initializeLazyLoading();
    initializeFilterPersistence();
});

/**
 * Image preview functionality for file uploads
 */
function initializeImagePreviews() {
    const imageInputs = document.querySelectorAll('input[type="file"]');
    
    imageInputs.forEach(input => {
        if (input.accept && input.accept.includes('image')) {
            input.addEventListener('change', function(e) {
                handleImagePreview(e.target);
            });
        }
    });
}

function handleImagePreview(input) {
    const file = input.files[0];
    if (!file) return;
    
    // Validate file type
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif'];
    if (!validTypes.includes(file.type)) {
        showAlert('Please select a valid image file (JPG, PNG, GIF)', 'danger');
        input.value = '';
        return;
    }
    
    // Validate file size (16MB limit)
    const maxSize = 16 * 1024 * 1024;
    if (file.size > maxSize) {
        showAlert('File size must be less than 16MB', 'danger');
        input.value = '';
        return;
    }
    
    // Create preview
    const reader = new FileReader();
    reader.onload = function(e) {
        createImagePreview(e.target.result, input);
    };
    reader.readAsDataURL(file);
}

function createImagePreview(src, input) {
    // Remove existing preview
    const existingPreview = document.querySelector('.image-preview');
    if (existingPreview) {
        existingPreview.remove();
    }
    
    // Create new preview using safe DOM methods
    const previewContainer = document.createElement('div');
    previewContainer.className = 'image-preview mt-3';
    
    // Create wrapper div
    const wrapper = document.createElement('div');
    wrapper.className = 'position-relative d-inline-block';
    
    // Create image element
    const img = document.createElement('img');
    img.src = src;
    img.className = 'img-fluid rounded border';
    img.style.maxHeight = '200px';
    
    // Create close button
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'btn btn-sm btn-danger position-absolute top-0 end-0 m-1';
    button.title = 'Remove image';
    button.onclick = function() { removeImagePreview(this); };
    
    // Create feather icon
    const icon = document.createElement('i');
    icon.setAttribute('data-feather', 'x');
    button.appendChild(icon);
    
    // Create help text
    const helpText = document.createElement('small');
    helpText.className = 'text-muted d-block mt-1';
    helpText.textContent = 'Preview - this image will be uploaded when you save';
    
    // Assemble the elements
    wrapper.appendChild(img);
    wrapper.appendChild(button);
    previewContainer.appendChild(wrapper);
    previewContainer.appendChild(helpText);
    
    // Insert after the file input
    input.parentNode.appendChild(previewContainer);
    
    // Re-initialize feather icons for the new button
    if (typeof feather !== 'undefined') {
        feather.replace();
    }
}

function removeImagePreview(button) {
    const preview = button.closest('.image-preview');
    const fileInput = preview.parentNode.querySelector('input[type="file"]');
    
    // Clear the file input
    fileInput.value = '';
    
    // Remove the preview
    preview.remove();
}

/**
 * Enhanced form validation
 */
function initializeFormValidation() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        // Real-time validation
        const inputs = form.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                validateField(this);
            });
            
            input.addEventListener('input', function() {
                // Clear previous error state on input
                this.classList.remove('is-invalid');
                const feedback = this.parentNode.querySelector('.invalid-feedback');
                if (feedback) {
                    feedback.style.display = 'none';
                }
            });
        });
        
        // Form submission validation
        form.addEventListener('submit', function(e) {
            if (!validateForm(this)) {
                e.preventDefault();
                e.stopPropagation();
            }
        });
    });
}

function validateField(field) {
    const value = field.value.trim();
    let isValid = true;
    let message = '';
    
    // Required field validation
    if (field.hasAttribute('required') && !value) {
        isValid = false;
        message = 'This field is required.';
    }
    
    // Email validation
    if (field.type === 'email' && value) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(value)) {
            isValid = false;
            message = 'Please enter a valid email address.';
        }
    }
    
    // Number validation
    if (field.type === 'number' && value) {
        const min = field.getAttribute('min');
        const max = field.getAttribute('max');
        const numValue = parseFloat(value);
        
        if (isNaN(numValue)) {
            isValid = false;
            message = 'Please enter a valid number.';
        } else if (min && numValue < parseFloat(min)) {
            isValid = false;
            message = `Value must be at least ${min}.`;
        } else if (max && numValue > parseFloat(max)) {
            isValid = false;
            message = `Value must be no more than ${max}.`;
        }
    }
    
    // Update field state
    if (!isValid) {
        field.classList.add('is-invalid');
        showFieldError(field, message);
    } else {
        field.classList.remove('is-invalid');
        hideFieldError(field);
    }
    
    return isValid;
}

function validateForm(form) {
    const fields = form.querySelectorAll('input[required], select[required], textarea[required]');
    let isValid = true;
    
    fields.forEach(field => {
        if (!validateField(field)) {
            isValid = false;
        }
    });
    
    return isValid;
}

function showFieldError(field, message) {
    let feedback = field.parentNode.querySelector('.invalid-feedback');
    if (!feedback) {
        feedback = document.createElement('div');
        feedback.className = 'invalid-feedback';
        field.parentNode.appendChild(feedback);
    }
    feedback.textContent = message;
    feedback.style.display = 'block';
}

function hideFieldError(field) {
    const feedback = field.parentNode.querySelector('.invalid-feedback');
    if (feedback) {
        feedback.style.display = 'none';
    }
}

/**
 * Search and filter enhancements
 */
function initializeSearchEnhancements() {
    const searchInputs = document.querySelectorAll('input[name="search_query"]');
    
    searchInputs.forEach(input => {
        // Debounced search
        let timeout;
        input.addEventListener('input', function() {
            clearTimeout(timeout);
            timeout = setTimeout(() => {
                if (this.value.length >= 3 || this.value.length === 0) {
                    // Auto-submit search after 500ms delay
                    // Uncomment the next line if you want auto-submit
                    // this.form.submit();
                }
            }, 500);
        });
        
        // Search suggestions (if implemented in future)
        input.addEventListener('focus', function() {
            // Placeholder for search suggestions
        });
    });
    
    // Clear all filters button
    const clearButtons = document.querySelectorAll('a[href*="clear"], .btn');
    const filteredClearButtons = Array.from(clearButtons).filter(btn => 
        btn.textContent.includes('Clear') || btn.getAttribute('href')?.includes('clear')
    );
    filteredClearButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            // Clear form fields
            const form = this.closest('form');
            if (form) {
                const inputs = form.querySelectorAll('input, select');
                inputs.forEach(input => {
                    if (input.type === 'text' || input.type === 'search') {
                        input.value = '';
                    } else if (input.tagName === 'SELECT') {
                        input.selectedIndex = 0;
                    }
                });
            }
        });
    });
}

/**
 * Initialize tooltips for better UX
 */
function initializeTooltips() {
    // Initialize Bootstrap tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"], [title]'));
    const tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Keyboard navigation enhancements
 */
function initializeKeyboardNavigation() {
    // Escape key to close modals and overlays
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            // Close any open dropdowns
            const openDropdowns = document.querySelectorAll('.dropdown-menu.show');
            openDropdowns.forEach(dropdown => {
                const toggle = dropdown.previousElementSibling;
                if (toggle) {
                    bootstrap.Dropdown.getInstance(toggle)?.hide();
                }
            });
        }
        
        // Ctrl/Cmd + K for search
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            const searchInput = document.querySelector('input[name="search_query"]');
            if (searchInput) {
                searchInput.focus();
                searchInput.select();
            }
        }
    });
    
    // Tab navigation improvements
    const focusableElements = 'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])';
    const modal = document.querySelector('.modal');
    
    if (modal) {
        modal.addEventListener('shown.bs.modal', function() {
            const focusable = modal.querySelectorAll(focusableElements);
            const firstFocusable = focusable[0];
            const lastFocusable = focusable[focusable.length - 1];
            
            firstFocusable?.focus();
            
            modal.addEventListener('keydown', function(e) {
                if (e.key === 'Tab') {
                    if (e.shiftKey) {
                        if (document.activeElement === firstFocusable) {
                            lastFocusable?.focus();
                            e.preventDefault();
                        }
                    } else {
                        if (document.activeElement === lastFocusable) {
                            firstFocusable?.focus();
                            e.preventDefault();
                        }
                    }
                }
            });
        });
    }
}

/**
 * Lazy loading for images
 */
function initializeLazyLoading() {
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    if (img.dataset.src) {
                        img.src = img.dataset.src;
                        img.classList.remove('lazy');
                        observer.unobserve(img);
                    }
                }
            });
        });
        
        const lazyImages = document.querySelectorAll('img[data-src]');
        lazyImages.forEach(img => imageObserver.observe(img));
    }
}

/**
 * Persist filter states in localStorage
 */
function initializeFilterPersistence() {
    const filterForm = document.querySelector('form[method="GET"]');
    if (!filterForm) return;
    
    const storageKey = 'artCollection_filters';
    
    // Load saved filters
    const savedFilters = localStorage.getItem(storageKey);
    if (savedFilters) {
        try {
            const filters = JSON.parse(savedFilters);
            Object.keys(filters).forEach(key => {
                const input = filterForm.querySelector(`[name="${key}"]`);
                if (input && !input.value) {
                    input.value = filters[key];
                }
            });
        } catch (e) {
            console.warn('Failed to load saved filters:', e);
        }
    }
    
    // Save filters on form submission
    filterForm.addEventListener('submit', function() {
        const formData = new FormData(this);
        const filters = {};
        for (let [key, value] of formData.entries()) {
            if (value) {
                filters[key] = value;
            }
        }
        localStorage.setItem(storageKey, JSON.stringify(filters));
    });
    
    // Clear saved filters when clear button is clicked
    const allButtons = filterForm.querySelectorAll('a[href*="clear"], .btn');
    const clearButton = Array.from(allButtons).find(btn => 
        btn.textContent.includes('Clear') || btn.getAttribute('href')?.includes('clear')
    );
    if (clearButton) {
        clearButton.addEventListener('click', function() {
            localStorage.removeItem(storageKey);
        });
    }
}

/**
 * Utility functions
 */
function showAlert(message, type = 'info') {
    const alertContainer = document.querySelector('.container');
    if (!alertContainer) return;
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible fade show`;
    
    // Create close button safely
    const closeButton = document.createElement('button');
    closeButton.type = 'button';
    closeButton.className = 'btn-close';
    closeButton.setAttribute('data-bs-dismiss', 'alert');
    
    // Add message as text content to prevent XSS
    alert.textContent = message;
    alert.appendChild(closeButton);
    
    // Insert after navbar or at top of container
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        navbar.insertAdjacentElement('afterend', alert);
    } else {
        alertContainer.insertBefore(alert, alertContainer.firstChild);
    }
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (alert.parentNode) {
            alert.remove();
        }
    }, 5000);
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Loading state management
function setLoadingState(element, loading = true) {
    if (loading) {
        element.classList.add('loading');
        element.setAttribute('aria-busy', 'true');
    } else {
        element.classList.remove('loading');
        element.removeAttribute('aria-busy');
    }
}

// Export functions for global use
window.ArtCollection = {
    showAlert,
    setLoadingState,
    removeImagePreview,
    debounce
};

// Console branding
console.log('%c🎨 Art Collection Manager', 'color: #6f42c1; font-size: 16px; font-weight: bold;');
console.log('Application initialized successfully');
