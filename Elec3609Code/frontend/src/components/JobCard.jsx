import React, { useState } from 'react';

const JobCard = ({ job, onBookmarkToggle, onViewDetails }) => {
    const [isBookmarking, setIsBookmarking] = useState(false);

    const handleBookmarkToggle = async () => {
        setIsBookmarking(true);
        try {
            await onBookmarkToggle(job.id, !job.is_bookmarked);
        } finally {
            setIsBookmarking(false);
        }
    };

    const getEmploymentTypeColor = (type) => {
        const colors = {
            'ft': 'success',
            'pt': 'primary',
            'casual': 'warning',
            'intern': 'info'
        };
        return colors[type] || 'secondary';
    };

    const formatEmploymentType = (type) => {
        const labels = {
            'ft': 'Full Time',
            'pt': 'Part Time',
            'casual': 'Casual',
            'intern': 'Internship'
        };
        return labels[type] || type;
    };

    const formatDate = (dateString) => {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric'
        });
    };

    const escapeHtml = (text) => {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    };

    return (
        <div className="col-md-6 col-lg-4 mb-4" data-job-id={job.id}>
            <div className="card h-100 job-card">
                <div className="card-body">
                    <div className="d-flex justify-content-between align-items-start mb-2">
                        <h5 className="card-title mb-0" title={job.title}>
                            {escapeHtml(job.title)}
                        </h5>
                        <button
                            className={`btn btn-sm btn-outline-primary bookmark-btn ${job.is_bookmarked ? 'bookmarked' : ''}`}
                            onClick={handleBookmarkToggle}
                            disabled={isBookmarking}
                            title={job.is_bookmarked ? 'Remove bookmark' : 'Add bookmark'}
                        >
                            {isBookmarking ? (
                                <span className="spinner-border spinner-border-sm" role="status"></span>
                            ) : (
                                <i className={`fas fa-star ${job.is_bookmarked ? 'text-warning' : ''}`}></i>
                            )}
                        </button>
                    </div>
                    
                    <h6 className="card-subtitle mb-2 text-muted">
                        {escapeHtml(job.organization?.name || 'Unknown Organization')}
                    </h6>
                    
                    <p className="card-text text-muted small">
                        {escapeHtml(job.description.substring(0, 120))}
                        {job.description.length > 120 ? '...' : ''}
                    </p>
                    
                    <div className="mb-2">
                        {job.tags && job.tags.map(tag => (
                            <span key={tag.id} className="badge bg-secondary me-1">
                                {escapeHtml(tag.name)}
                            </span>
                        ))}
                    </div>
                    
                    <div className="d-flex justify-content-between align-items-center mb-2">
                        <span className={`badge bg-${getEmploymentTypeColor(job.employment_type)}`}>
                            {formatEmploymentType(job.employment_type)}
                        </span>
                        {job.location && (
                            <small className="text-muted">
                                <i className="fas fa-map-marker-alt"></i> {escapeHtml(job.location.display_name)}
                            </small>
                        )}
                    </div>
                    
                    <div className="d-flex justify-content-between align-items-center">
                        <small className="text-muted">
                            Posted {formatDate(job.created_at)}
                        </small>
                        <button
                            className="btn btn-primary btn-sm"
                            onClick={() => onViewDetails(job.id)}
                        >
                            View Details
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default JobCard;
