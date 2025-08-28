import React, { useState, useEffect, useCallback } from 'react';
import JobFilter from './components/JobFilter';
import JobCard from './components/JobCard';

// Helper function to get CSRF token from DOM
const getCSRFToken = () => {
    const container = document.getElementById('react-job-board');
    return container ? container.dataset.csrfToken : '';
};

// Helper function to get user info from DOM
const getUserInfo = () => {
    const container = document.getElementById('react-job-board');
    if (!container) return {};
    
    return {
        id: container.dataset.userId,
        username: container.dataset.username
    };
};

const App = () => {
    const [jobs, setJobs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [filters, setFilters] = useState({});
    const [pagination, setPagination] = useState({
        currentPage: 1,
        totalPages: 1,
        totalCount: 0,
        pageSize: 10
    });

    // Load initial jobs from DOM data
    const loadInitialJobs = useCallback(() => {
        const container = document.getElementById('react-job-board');
        if (container && container.dataset.initialJobs) {
            try {
                const initialJobs = JSON.parse(container.dataset.initialJobs);
                setJobs(initialJobs);
                setPagination({
                    currentPage: 1,
                    totalPages: Math.ceil(initialJobs.length / 10),
                    totalCount: initialJobs.length,
                    pageSize: 10
                });
                setLoading(false);
            } catch (err) {
                console.error('Error parsing initial jobs:', err);
                setError('Failed to load initial jobs data.');
            }
        }
    }, []);

    // Load jobs from Django API (for filtering/searching)
    const loadJobs = useCallback(async (currentFilters = filters, page = 1) => {
        setLoading(true);
        setError(null);
        
        try {
            const params = new URLSearchParams();
            
            // Add filters
            Object.entries(currentFilters).forEach(([key, value]) => {
                if (value) params.append(key, value);
            });
            
            // Add pagination
            params.append('page', page);
            
            const response = await fetch(`/api/jobs/?${params}`, {
                method: 'GET',
                credentials: 'same-origin', // Include cookies
                headers: {
                    'X-CSRFToken': getCSRFToken(),
                    'Content-Type': 'application/json'
                }
            });
            
            if (!response.ok) {
                if (response.status === 401) {
                    throw new Error('Authentication required. Please log in again.');
                } else if (response.status === 403) {
                    throw new Error('Access denied. You may not have permission to view jobs.');
                } else {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
            }
            
            const data = await response.json();
            
            setJobs(data.results || []);
            setPagination({
                currentPage: data.current_page || 1,
                totalPages: data.total_pages || 1,
                totalCount: data.count || 0,
                pageSize: data.page_size || 10
            });
            
        } catch (err) {
            console.error('Error loading jobs:', err);
            setError(err.message || 'Failed to load jobs. Please try again.');
        } finally {
            setLoading(false);
        }
    }, [filters]);

    // Handle filter changes
    const handleFiltersChange = useCallback((newFilters) => {
        setFilters(newFilters);
    }, []);

    // Handle search
    const handleSearch = useCallback(async (searchFilters) => {
        setFilters(searchFilters);
        await loadJobs(searchFilters, 1);
    }, [loadJobs]);

    // Handle bookmark toggle
    const handleBookmarkToggle = useCallback(async (jobId, isBookmarking) => {
        try {
            const method = isBookmarking ? 'POST' : 'DELETE';
            const response = await fetch(`/api/jobs/${jobId}/bookmark/`, {
                method: method,
                headers: {
                    'X-CSRFToken': getCSRFToken(),
                    'Content-Type': 'application/json'
                }
            });

            if (response.ok) {
                // Update local state
                setJobs(prevJobs => 
                    prevJobs.map(job => 
                        job.id === jobId 
                            ? { ...job, is_bookmarked: isBookmarking }
                            : job
                    )
                );
                
                // Show success message
                showToast(
                    isBookmarking ? 'Job bookmarked!' : 'Bookmark removed!',
                    'success'
                );
            } else {
                throw new Error('Failed to update bookmark');
            }
        } catch (error) {
            console.error('Error toggling bookmark:', error);
            showToast('Failed to update bookmark', 'error');
        }
    }, []);

    // Handle view details
    const handleViewDetails = useCallback((jobId) => {
        window.location.href = `/jobs/${jobId}/`;
    }, []);

    // Handle pagination
    const handlePageChange = useCallback((page) => {
        loadJobs(filters, page);
    }, [loadJobs, filters]);

    // Load initial jobs
    useEffect(() => {
        loadInitialJobs();
    }, [loadInitialJobs]);

    // Get CSRF token
    const getCSRFToken = () => {
        return document.querySelector('[name=csrfmiddlewaretoken]')?.value || 
               document.cookie.split('; ').find(row => row.startsWith('csrftoken='))?.split('=')[1] || '';
    };

    // Show toast notification
    const showToast = (message, type = 'info') => {
        // Use the existing toast system from Django
        if (window.showToast) {
            window.showToast(message, type);
        } else {
            // Fallback alert
            alert(message);
        }
    };

    // Render loading state
    if (loading && jobs.length === 0) {
        return (
            <div className="text-center py-5">
                <div className="spinner-border text-primary" role="status">
                    <span className="visually-hidden">Loading...</span>
                </div>
                <p className="mt-2 text-muted">Loading jobs...</p>
            </div>
        );
    }

    // Render error state
    if (error) {
        return (
            <div className="text-center py-5">
                <div className="alert alert-danger" role="alert">
                    <i className="fas fa-exclamation-triangle"></i>
                    {error}
                </div>
                <button 
                    className="btn btn-outline-primary" 
                    onClick={() => loadJobs()}
                >
                    <i className="fas fa-redo"></i> Try Again
                </button>
            </div>
        );
    }

    return (
        <div className="react-job-board">
            {/* Job Filter Component */}
            <JobFilter 
                onFiltersChange={handleFiltersChange}
                onSearch={handleSearch}
            />
            
            {/* Results Header */}
            <div className="results-header mb-4">
                <div className="d-flex justify-content-between align-items-center">
                    <div>
                        <h5 className="mb-0">Search Results</h5>
                        <small className="text-muted">
                            {pagination.totalCount} job{pagination.totalCount !== 1 ? 's' : ''} found
                        </small>
                    </div>
                    <div className="d-flex align-items-center">
                        {loading && (
                            <div className="spinner-border spinner-border-sm text-primary me-2" role="status">
                                <span className="visually-hidden">Loading...</span>
                            </div>
                        )}
                        <span className="text-muted small">Real-time updates</span>
                    </div>
                </div>
            </div>
            
            {/* Jobs Grid */}
            <div className="jobs-grid">
                <div className="row row-cols-1 row-cols-md-2 row-cols-lg-3 g-4">
                    {jobs.map(job => (
                        <JobCard
                            key={job.id}
                            job={job}
                            onBookmarkToggle={handleBookmarkToggle}
                            onViewDetails={handleViewDetails}
                        />
                    ))}
                </div>
            </div>
            
            {/* Empty State */}
            {jobs.length === 0 && !loading && (
                <div className="text-center py-5">
                    <div className="empty-state">
                        <i className="fas fa-search fa-3x text-muted mb-3"></i>
                        <h4 className="text-muted">No jobs found</h4>
                        <p className="text-muted mb-3">Try adjusting your search criteria or filters</p>
                        <button 
                            className="btn btn-outline-primary"
                            onClick={() => {
                                setFilters({});
                                loadJobs({}, 1);
                            }}
                        >
                            <i className="fas fa-times"></i> Clear Filters
                        </button>
                    </div>
                </div>
            )}
            
            {/* Pagination */}
            {pagination.totalPages > 1 && (
                <nav aria-label="Job pagination" className="mt-4">
                    <ul className="pagination justify-content-center">
                        {/* Previous button */}
                        {pagination.currentPage > 1 && (
                            <li className="page-item">
                                <button 
                                    className="page-link"
                                    onClick={() => handlePageChange(pagination.currentPage - 1)}
                                >
                                    <i className="fas fa-chevron-left"></i> Previous
                                </button>
                            </li>
                        )}
                        
                        {/* Page numbers */}
                        {Array.from({ length: pagination.totalPages }, (_, i) => i + 1)
                            .filter(page => 
                                page === 1 || 
                                page === pagination.totalPages || 
                                Math.abs(page - pagination.currentPage) <= 2
                            )
                            .map(page => (
                                <li key={page} className={`page-item ${page === pagination.currentPage ? 'active' : ''}`}>
                                    <button 
                                        className="page-link"
                                        onClick={() => handlePageChange(page)}
                                    >
                                        {page}
                                    </button>
                                </li>
                            ))
                        }
                        
                        {/* Next button */}
                        {pagination.currentPage < pagination.totalPages && (
                            <li className="page-item">
                                <button 
                                    className="page-link"
                                    onClick={() => handlePageChange(pagination.currentPage + 1)}
                                >
                                    Next <i className="fas fa-chevron-right"></i>
                                </button>
                            </li>
                        )}
                    </ul>
                </nav>
            )}
        </div>
    );
};

export default App;
