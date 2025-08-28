/**
 * Job Search & Filtering with AJAX
 * Provides instant search results, filtering, and pagination
 */

class JobSearch {
    constructor() {
        this.currentPage = 1;
        this.currentFilters = {};
        this.jobsContainer = null;
        this.paginationContainer = null;
        this.loadingElement = null;
        this.resultsCountElement = null;
        
        this.init();
    }
    
    init() {
        // Find DOM elements
        this.jobsContainer = document.getElementById('jobs-container');
        this.paginationContainer = document.getElementById('pagination-container');
        this.loadingElement = document.getElementById('loading-jobs');
        this.resultsCountElement = document.getElementById('results-count');
        
        if (!this.jobsContainer) {
            console.warn('Jobs container not found');
            return;
        }
        
        // Bind event listeners
        this.bindEvents();
        
        // Load initial jobs
        this.loadJobs();
    }
    
    bindEvents() {
        // Search form submission
        const searchForm = document.getElementById('job-search-form');
        if (searchForm) {
            searchForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleSearch();
            });
        }
        
        // Filter changes
        const filterInputs = document.querySelectorAll('.job-filter');
        filterInputs.forEach(input => {
            input.addEventListener('change', () => {
                this.currentPage = 1; // Reset to first page
                this.loadJobs();
            });
        });
        
        // Search input with debouncing
        const searchInput = document.getElementById('search-query');
        if (searchInput) {
            let debounceTimer;
            searchInput.addEventListener('input', (e) => {
                clearTimeout(debounceTimer);
                debounceTimer = setTimeout(() => {
                    this.currentPage = 1;
                    this.loadJobs();
                }, 300); // 300ms delay
            });
        }
        
        // Clear filters button
        const clearFiltersBtn = document.getElementById('clear-filters');
        if (clearFiltersBtn) {
            clearFiltersBtn.addEventListener('click', () => {
                this.clearFilters();
            });
        }
    }
    
    async loadJobs() {
        try {
            this.showLoading(true);
            
            // Build query parameters
            const params = this.buildQueryParams();
            
            // Make API request
            const response = await fetch(`/api/jobs/?${params}`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            
            // Update UI
            this.renderJobs(data.results);
            this.renderPagination(data);
            this.updateResultsCount(data.count);
            this.updateFiltersDisplay(data.filters_applied);
            
        } catch (error) {
            console.error('Error loading jobs:', error);
            this.showError('Failed to load jobs. Please try again.');
        } finally {
            this.showLoading(false);
        }
    }
    
    buildQueryParams() {
        const params = new URLSearchParams();
        
        // Add current page
        params.append('page', this.currentPage);
        
        // Add search query
        const searchQuery = document.getElementById('search-query')?.value;
        if (searchQuery) {
            params.append('q', searchQuery);
        }
        
        // Add filters
        const filters = {
            tag: document.getElementById('filter-tag')?.value,
            org: document.getElementById('filter-org')?.value,
            type: document.getElementById('filter-type')?.value,
            loc: document.getElementById('filter-location')?.value
        };
        
        Object.entries(filters).forEach(([key, value]) => {
            if (value) {
                params.append(key, value);
            }
        });
        
        return params.toString();
    }
    
    renderJobs(jobs) {
        if (!this.jobsContainer) return;
        
        if (jobs.length === 0) {
            this.jobsContainer.innerHTML = this.renderEmptyState();
            return;
        }
        
        const jobsHTML = jobs.map(job => this.renderJobCard(job)).join('');
        this.jobsContainer.innerHTML = jobsHTML;
        
        // Bind bookmark and apply events
        this.bindJobCardEvents();
    }
    
    renderJobCard(job) {
        const tagsHTML = job.tags.map(tag => 
            `<span class="badge bg-secondary me-1">${tag.name}</span>`
        ).join('');
        
        const locationHTML = job.location ? 
            `<small class="text-muted"><i class="fas fa-map-marker-alt"></i> ${job.location.display_name}</small>` : '';
        
        return `
            <div class="col-md-6 col-lg-4 mb-4" data-job-id="${job.id}">
                <div class="card h-100 job-card">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-start mb-2">
                            <h5 class="card-title mb-0">${this.escapeHtml(job.title)}</h5>
                            <button class="btn btn-sm btn-outline-primary bookmark-btn" 
                                    data-job-id="${job.id}" 
                                    data-bookmarked="${job.is_bookmarked || false}">
                                <i class="fas fa-star${job.is_bookmarked ? ' text-warning' : ''}"></i>
                            </button>
                        </div>
                        
                        <h6 class="card-subtitle mb-2 text-muted">
                            ${this.escapeHtml(job.organization?.name || 'Unknown Organization')}
                        </h6>
                        
                        <p class="card-text text-muted small">
                            ${this.escapeHtml(job.description.substring(0, 120))}${job.description.length > 120 ? '...' : ''}
                        </p>
                        
                        <div class="mb-2">
                            ${tagsHTML}
                        </div>
                        
                        <div class="d-flex justify-content-between align-items-center mb-2">
                            <span class="badge bg-${this.getEmploymentTypeColor(job.employment_type)}">
                                ${this.formatEmploymentType(job.employment_type)}
                            </span>
                            ${locationHTML}
                        </div>
                        
                        <div class="d-flex justify-content-between align-items-center">
                            <small class="text-muted">
                                Posted ${this.formatDate(job.created_at)}
                            </small>
                            <a href="/jobs/${job.id}/" class="btn btn-primary btn-sm">
                                View Details
                            </a>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }
    
    renderEmptyState() {
        return `
            <div class="col-12 text-center py-5">
                <div class="empty-state">
                    <i class="fas fa-search fa-3x text-muted mb-3"></i>
                    <h4 class="text-muted">No jobs found</h4>
                    <p class="text-muted mb-3">Try adjusting your search criteria or filters</p>
                    <button class="btn btn-outline-primary" id="clear-filters">
                        <i class="fas fa-times"></i> Clear Filters
                    </button>
                </div>
            </div>
        `;
    }
    
    renderPagination(data) {
        if (!this.paginationContainer) return;
        
        const { current_page, total_pages, count, page_size } = data;
        
        if (total_pages <= 1) {
            this.paginationContainer.innerHTML = '';
            return;
        }
        
        let paginationHTML = `
            <div class="d-flex justify-content-between align-items-center">
                <div class="text-muted">
                    Showing ${((current_page - 1) * page_size) + 1} to ${Math.min(current_page * page_size, count)} of ${count} jobs
                </div>
                <nav aria-label="Job pagination">
                    <ul class="pagination mb-0">
        `;
        
        // Previous button
        if (data.previous) {
            paginationHTML += `
                <li class="page-item">
                    <button class="page-link" data-page="${data.previous}">
                        <i class="fas fa-chevron-left"></i> Previous
                    </button>
                </li>
            `;
        }
        
        // Page numbers
        const startPage = Math.max(1, current_page - 2);
        const endPage = Math.min(total_pages, current_page + 2);
        
        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <li class="page-item ${i === current_page ? 'active' : ''}">
                    <button class="page-link" data-page="${i}">${i}</button>
                </li>
            `;
        }
        
        // Next button
        if (data.next) {
            paginationHTML += `
                <li class="page-item">
                    <button class="page-link" data-page="${data.next}">
                        Next <i class="fas fa-chevron-right"></i>
                    </button>
                </li>
            `;
        }
        
        paginationHTML += `
                    </ul>
                </nav>
            </div>
        `;
        
        this.paginationContainer.innerHTML = paginationHTML;
        
        // Bind pagination events
        this.bindPaginationEvents();
    }
    
    bindPaginationEvents() {
        const pageButtons = this.paginationContainer.querySelectorAll('.page-link');
        pageButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                e.preventDefault();
                const page = parseInt(button.dataset.page);
                if (page && page !== this.currentPage) {
                    this.currentPage = page;
                    this.loadJobs();
                    // Scroll to top of jobs container
                    this.jobsContainer.scrollIntoView({ behavior: 'smooth' });
                }
            });
        });
    }
    
    bindJobCardEvents() {
        // Bookmark buttons
        const bookmarkBtns = document.querySelectorAll('.bookmark-btn');
        bookmarkBtns.forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                this.toggleBookmark(btn);
            });
        });
    }
    
    async toggleBookmark(button) {
        const jobId = button.dataset.jobId;
        const isBookmarked = button.dataset.bookmarked === 'true';
        
        try {
            const method = isBookmarked ? 'DELETE' : 'POST';
            const response = await fetch(`/api/jobs/${jobId}/bookmark/`, {
                method: method,
                headers: {
                    'X-CSRFToken': this.getCSRFToken(),
                    'Content-Type': 'application/json'
                }
            });
            
            if (response.ok) {
                // Update button state
                button.dataset.bookmarked = (!isBookmarked).toString();
                const icon = button.querySelector('i');
                
                if (!isBookmarked) {
                    icon.classList.add('text-warning');
                    this.showToast('Job bookmarked!', 'success');
                } else {
                    icon.classList.remove('text-warning');
                    this.showToast('Bookmark removed!', 'info');
                }
            } else {
                throw new Error('Failed to update bookmark');
            }
            
        } catch (error) {
            console.error('Error toggling bookmark:', error);
            this.showToast('Failed to update bookmark', 'error');
        }
    }
    
    handleSearch() {
        this.currentPage = 1;
        this.loadJobs();
    }
    
    clearFilters() {
        // Reset all filter inputs
        const filterInputs = document.querySelectorAll('.job-filter');
        filterInputs.forEach(input => {
            input.value = '';
        });
        
        // Clear search query
        const searchInput = document.getElementById('search-query');
        if (searchInput) {
            searchInput.value = '';
        }
        
        // Reset current page and load jobs
        this.currentPage = 1;
        this.loadJobs();
    }
    
    updateResultsCount(count) {
        if (this.resultsCountElement) {
            this.resultsCountElement.textContent = `${count} job${count !== 1 ? 's' : ''} found`;
        }
    }
    
    updateFiltersDisplay(filters) {
        // Update any filter display elements
        const activeFilters = Object.entries(filters).filter(([key, value]) => value);
        
        if (activeFilters.length > 0) {
            // Show active filters summary
            console.log('Active filters:', activeFilters);
        }
    }
    
    showLoading(show) {
        if (this.loadingElement) {
            this.loadingElement.style.display = show ? 'block' : 'none';
        }
        
        if (this.jobsContainer && show) {
            this.jobsContainer.innerHTML = `
                <div class="col-12 text-center py-5">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                    <p class="mt-2 text-muted">Loading jobs...</p>
                </div>
            `;
        }
    }
    
    showError(message) {
        if (this.jobsContainer) {
            this.jobsContainer.innerHTML = `
                <div class="col-12 text-center py-5">
                    <div class="alert alert-danger" role="alert">
                        <i class="fas fa-exclamation-triangle"></i>
                        ${message}
                    </div>
                    <button class="btn btn-outline-primary" onclick="jobSearch.loadJobs()">
                        <i class="fas fa-redo"></i> Try Again
                    </button>
                </div>
            `;
        }
    }
    
    showToast(message, type = 'info') {
        // Simple toast notification
        const toast = document.createElement('div');
        toast.className = `toast toast-${type} position-fixed`;
        toast.style.cssText = 'top: 20px; right: 20px; z-index: 9999;';
        toast.innerHTML = `
            <div class="alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        
        document.body.appendChild(toast);
        
        // Auto-remove after 3 seconds
        setTimeout(() => {
            if (toast.parentNode) {
                toast.parentNode.removeChild(toast);
            }
        }, 3000);
    }
    
    // Utility methods
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    getEmploymentTypeColor(type) {
        const colors = {
            'ft': 'success',
            'pt': 'primary',
            'casual': 'warning',
            'intern': 'info'
        };
        return colors[type] || 'secondary';
    }
    
    formatEmploymentType(type) {
        const labels = {
            'ft': 'Full Time',
            'pt': 'Part Time',
            'casual': 'Casual',
            'intern': 'Internship'
        };
        return labels[type] || type;
    }
    
    formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric'
        });
    }
    
    getCSRFToken() {
        return document.querySelector('[name=csrfmiddlewaretoken]')?.value || 
               document.cookie.split('; ').find(row => row.startsWith('csrftoken='))?.split('=')[1] || '';
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    window.jobSearch = new JobSearch();
});
