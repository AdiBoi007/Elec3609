import React, { useState, useEffect, useCallback } from 'react';

const JobFilter = ({ onFiltersChange, onSearch }) => {
    const [filters, setFilters] = useState({
        query: '',
        tag: '',
        org: '',
        type: '',
        location: ''
    });
    
    const [searchQuery, setSearchQuery] = useState('');
    const [isLoading, setIsLoading] = useState(false);

    // Debounced search effect
    useEffect(() => {
        const timer = setTimeout(() => {
            if (searchQuery !== filters.query) {
                setFilters(prev => ({ ...prev, query: searchQuery }));
            }
        }, 300);

        return () => clearTimeout(timer);
    }, [searchQuery, filters.query]);

    // Notify parent of filter changes
    useEffect(() => {
        onFiltersChange(filters);
    }, [filters, onFiltersChange]);

    const handleFilterChange = (key, value) => {
        setFilters(prev => ({ ...prev, [key]: value }));
    };

    const handleSearch = useCallback(() => {
        setIsLoading(true);
        onSearch(filters).finally(() => setIsLoading(false));
    }, [filters, onSearch]);

    const clearFilters = () => {
        setFilters({
            query: '',
            tag: '',
            org: '',
            type: '',
            location: ''
        });
        setSearchQuery('');
    };

    return (
        <div className="job-filter-container">
            <div className="filter-section">
                <div className="row g-3">
                    <div className="col-md-3">
                        <label htmlFor="search-query" className="form-label">
                            <i className="fas fa-search"></i> Search
                        </label>
                        <input
                            type="text"
                            className="form-control"
                            id="search-query"
                            placeholder="Job title, description, or organization"
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                        />
                    </div>
                    
                    <div className="col-md-2">
                        <label htmlFor="filter-tag" className="form-label">
                            <i className="fas fa-tag"></i> Tag
                        </label>
                        <select
                            className="form-select"
                            id="filter-tag"
                            value={filters.tag}
                            onChange={(e) => handleFilterChange('tag', e.target.value)}
                        >
                            <option value="">All Tags</option>
                            <option value="python">Python</option>
                            <option value="javascript">JavaScript</option>
                            <option value="react">React</option>
                            <option value="django">Django</option>
                            <option value="fullstack">Full Stack</option>
                        </select>
                    </div>
                    
                    <div className="col-md-2">
                        <label htmlFor="filter-org" className="form-label">
                            <i className="fas fa-building"></i> Organization
                        </label>
                        <select
                            className="form-select"
                            id="filter-org"
                            value={filters.org}
                            onChange={(e) => handleFilterChange('org', e.target.value)}
                        >
                            <option value="">All Organizations</option>
                            <option value="compsoc">CompSoc</option>
                            <option value="university">University</option>
                            <option value="startup">Startup</option>
                        </select>
                    </div>
                    
                    <div className="col-md-2">
                        <label htmlFor="filter-type" className="form-label">
                            <i className="fas fa-briefcase"></i> Type
                        </label>
                        <select
                            className="form-select"
                            id="filter-type"
                            value={filters.type}
                            onChange={(e) => handleFilterChange('type', e.target.value)}
                        >
                            <option value="">All Types</option>
                            <option value="ft">Full Time</option>
                            <option value="pt">Part Time</option>
                            <option value="casual">Casual</option>
                            <option value="intern">Internship</option>
                        </select>
                    </div>
                    
                    <div className="col-md-2">
                        <label htmlFor="filter-location" className="form-label">
                            <i className="fas fa-map-marker-alt"></i> Location
                        </label>
                        <select
                            className="form-select"
                            id="filter-location"
                            value={filters.location}
                            onChange={(e) => handleFilterChange('location', e.target.value)}
                        >
                            <option value="">All Locations</option>
                            <option value="1">Sydney</option>
                            <option value="2">Melbourne</option>
                            <option value="3">Brisbane</option>
                        </select>
                    </div>
                    
                    <div className="col-md-1">
                        <label className="form-label">&nbsp;</label>
                        <div className="d-grid">
                            <button
                                type="button"
                                className="btn btn-outline-secondary"
                                onClick={clearFilters}
                                title="Clear all filters"
                            >
                                <i className="fas fa-times"></i>
                            </button>
                        </div>
                    </div>
                </div>
                
                <div className="row mt-3">
                    <div className="col-12 text-center">
                        <button
                            type="button"
                            className="btn btn-primary"
                            onClick={handleSearch}
                            disabled={isLoading}
                        >
                            {isLoading ? (
                                <>
                                    <span className="spinner-border spinner-border-sm me-2" role="status"></span>
                                    Searching...
                                </>
                            ) : (
                                <>
                                    <i className="fas fa-search me-2"></i>
                                    Apply Filters
                                </>
                            )}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default JobFilter;
