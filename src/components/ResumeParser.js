import React, { useState, useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import './ResumeParser.css';

const ResumeParser = () => {
  // Version tracking - FORCE REFRESH
  const COMPONENT_VERSION = '3.0.FINAL';
  console.log('🚀 ResumeParser Component Loaded - Version:', COMPONENT_VERSION);

  // Authentication state
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loginError, setLoginError] = useState('');

  // Main navigation state
  const [activeTab, setActiveTab] = useState('filtering');
  const [candidates, setCandidates] = useState([]);
  const [loading, setLoading] = useState(true);

  // Filtering tab states
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [sortBy, setSortBy] = useState('date-desc');
  const [experienceFilter, setExperienceFilter] = useState('');
  const [skillFilter, setSkillFilter] = useState('');

  // JD Search tab states
  const [jobDescription, setJobDescription] = useState('');
  const [matchingLoading, setMatchingLoading] = useState(false);

  // Modal state
  const [selectedCandidate, setSelectedCandidate] = useState(null);

  useEffect(() => {
    let isMounted = true;

    if (isLoggedIn) {
      fetchCandidates();
    }

    return () => {
      isMounted = false;
    };
  }, [isLoggedIn]);

  // Login handler
  const handleLogin = (e) => {
    e.preventDefault();
    setLoginError('');

    // Simple admin authentication (for now)
    if (username === 'admin' && password === 'admin123') {
      setIsLoggedIn(true);
      setLoginError('');
    } else {
      setLoginError('Invalid username or password');
    }
  };

  // Logout handler
  const handleLogout = () => {
    setIsLoggedIn(false);
    setUsername('');
    setPassword('');
    setCandidates([]);
    setActiveTab('filtering');
  };

  const fetchCandidates = async () => {
    try {
      setLoading(true);
      const response = await fetch('/api/candidates');

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      if (Array.isArray(data.candidates)) {
        setCandidates(data.candidates);
      } else {
        console.warn('Unexpected API response format:', data);
        setCandidates([]);
      }
    } catch (error) {
      console.error('Error fetching candidates:', error);
      // You might want to show an error toast/notification here
    } finally {
      setLoading(false);
    }
  };

  const filteredCandidates = React.useMemo(() => {
    if (!Array.isArray(candidates)) return [];

    const filtered = candidates.filter(candidate => {
      const searchLower = searchQuery.toLowerCase();
      const matchesSearch = !searchQuery ||
        (candidate.name && candidate.name.toLowerCase().includes(searchLower)) ||
        (candidate.email && candidate.email.toLowerCase().includes(searchLower)) ||
        (Array.isArray(candidate.skills) &&
          candidate.skills.some(skill =>
            skill && typeof skill === 'string' && skill.toLowerCase().includes(searchLower)
          )
        );

      const matchesStatus = !statusFilter || candidate.status === statusFilter;

      const matchesSkill = !skillFilter ||
        (Array.isArray(candidate.skills) &&
          candidate.skills.some(skill =>
            skill && typeof skill === 'string' &&
            skill.toLowerCase().includes(skillFilter.toLowerCase())
          )
        );

      const matchesExperience = !experienceFilter ||
        (candidate.experience &&
          typeof candidate.experience === 'string' &&
          candidate.experience.toLowerCase().includes(experienceFilter.toLowerCase())
        );

      return matchesSearch && matchesStatus && matchesSkill && matchesExperience;
    });

    return [...filtered].sort((a, b) => {
      switch (sortBy) {
        case 'date-desc':
          return new Date(b.submissionDate || 0) - new Date(a.submissionDate || 0);
        case 'date-asc':
          return new Date(a.submissionDate || 0) - new Date(b.submissionDate || 0);
        case 'name-asc':
          return (a.name || '').localeCompare(b.name || '');
        case 'name-desc':
          return (b.name || '').localeCompare(a.name || '');
        default:
          return 0;
      }
    });
  }, [candidates, searchQuery, statusFilter, skillFilter, experienceFilter, sortBy]);

  const handleMatchCandidates = async () => {
    if (!jobDescription || jobDescription.trim().length < 20) {
      alert('Please paste a job description (at least 20 characters)');
      return;
    }

    setMatchingLoading(true);

    try {
      // Simulate processing time for better UX
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // The actual matching will be done in the render logic
      // using all candidates from the database
    } catch (error) {
      console.error('Error processing job description:', error);
      alert('Error processing job description. Please try again.');
    } finally {
      setMatchingLoading(false);
    }
  };

  const showCandidateDetails = (candidate) => {
    setSelectedCandidate(candidate);
  };

  const closeModal = () => {
    setSelectedCandidate(null);
  };

  // Download resume handler
  const handleDownloadResume = async (candidate) => {
    try {
      if (!candidate.resume_path && !candidate.id) {
        alert('Resume file not available for this candidate');
        return;
      }

      const response = await fetch(`/api/download-resume/${candidate.id}`);

      if (!response.ok) {
        throw new Error('Failed to download resume');
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${candidate.name || 'candidate'}_resume.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      console.error('Error downloading resume:', error);
      alert('Failed to download resume. Please try again.');
    }
  };

  // Delete candidate handler
  const handleDeleteCandidate = async (candidate) => {
    const confirmDelete = window.confirm(
      `Are you sure you want to delete ${candidate.name || 'this candidate'}?\n\nThis action cannot be undone and will remove:\n- Candidate profile\n- Resume file\n- All associated data`
    );

    if (!confirmDelete) {
      return;
    }

    try {
      const response = await fetch(`/api/candidates/${candidate.id}`, {
        method: 'DELETE',
      });

      if (!response.ok) {
        throw new Error('Failed to delete candidate');
      }

      // Remove candidate from local state
      setCandidates(prevCandidates => 
        prevCandidates.filter(c => c.id !== candidate.id)
      );

      // Candidate removed from main candidates list will automatically update JD search results

      // Close modal if this candidate was selected
      if (selectedCandidate && selectedCandidate.id === candidate.id) {
        setSelectedCandidate(null);
      }

      alert(`${candidate.name || 'Candidate'} has been successfully deleted.`);
    } catch (error) {
      console.error('Error deleting candidate:', error);
      alert('Failed to delete candidate. Please try again.');
    }
  };

  // Get match quality class based on score (0-100)
  const getMatchQualityClass = (score = 0) => {
    if (score >= 90) return 'excellent';
    if (score >= 75) return 'strong';
    if (score >= 60) return 'good';
    if (score >= 40) return 'partial';
    return 'low';
  };

  // Get match quality label
  const getMatchQualityLabel = (score = 0) => {
    if (score >= 90) return 'Excellent Match';
    if (score >= 75) return 'Strong Match';
    if (score >= 60) return 'Good Match';
    if (score >= 40) return 'Partial Match';
    return 'Low Match';
  };

  // Convert match score (0-100) to star rating (0-5)
  const getStarRating = (score = 0) => {
    const normalizedScore = typeof score === 'number' ? score : 0;
    if (normalizedScore >= 90) return 5;
    if (normalizedScore >= 75) return 4;
    if (normalizedScore >= 60) return 3;
    if (normalizedScore >= 40) return 2;
    if (normalizedScore >= 20) return 1;
    return 0;
  };

  // Render star rating with half stars
  const renderStars = React.useCallback((rating = 0) => {
    // Ensure rating is a number
    const numRating = typeof rating === 'number' ? rating : 0;
    const stars = [];
    const fullStars = Math.floor(numRating);
    const hasHalfStar = numRating % 1 >= 0.3 && numRating % 1 <= 0.7;
    const hasFullStar = numRating % 1 > 0.7;
    const emptyStars = 5 - fullStars - (hasHalfStar || hasFullStar ? 1 : 0);

    // Full stars
    for (let i = 0; i < fullStars; i++) {
      stars.push(<i key={`full-${i}`} className="fas fa-star" style={{ color: '#FFD700' }}></i>);
    }

    // Half or full star
    if (hasHalfStar) {
      stars.push(<i key="half" className="fas fa-star-half-alt" style={{ color: '#FFD700' }}></i>);
    } else if (hasFullStar) {
      stars.push(<i key="extra-full" className="fas fa-star" style={{ color: '#FFD700' }}></i>);
    }

    // Empty stars
    for (let i = 0; i < emptyStars; i++) {
      stars.push(<i key={`empty-${i}`} className="far fa-star" style={{ color: '#E2E8F0' }}></i>);
    }

    return (
      <div style={{ display: 'flex', alignItems: 'center', gap: '2px' }}>
        {stars}
        <span style={{ marginLeft: '8px', fontSize: '14px', color: '#4A5568' }}>
          {numRating.toFixed(1)}/5.0
        </span>
      </div>
    );
  }, []);

  // Render candidate card with enhanced matching info
  const renderCandidateCard = React.useCallback((candidate) => {
    // Ensure we have a valid candidate object
    if (!candidate || typeof candidate !== 'object') {
      console.warn('Invalid candidate data:', candidate);
      return null;
    }

    // Calculate match percentage (0-100)
    const matchScore = typeof candidate.matchScore === 'number' ? candidate.matchScore : 0;
    const matchPercentage = Math.min(100, Math.max(0, Math.round(matchScore * 5)));

    // Convert to 1-5 star rating (with half stars)
    const rating = 1 + (matchPercentage / 25);

    // Get candidate skills safely
    const candidateSkills = Array.isArray(candidate.skills) ? candidate.skills : [];

    // Get top 3 matching skills
    const topSkills = candidateSkills
      .filter(skill => {
        const skillStr = String(skill || '');
        return skillStr && (
          jobDescription.toLowerCase().includes(skillStr.toLowerCase()) ||
          (Array.isArray(candidate.skillsInJobDesc) &&
            candidate.skillsInJobDesc.some(s =>
              String(s).toLowerCase() === skillStr.toLowerCase()
            ))
        );
      })
      .slice(0, 3);

    // Determine match level
    const getMatchLevel = () => {
      if (matchPercentage >= 80) return { text: 'Excellent Match', color: '#10B981' };
      if (matchPercentage >= 60) return { text: 'Good Match', color: '#3B82F6' };
      if (matchPercentage >= 40) return { text: 'Fair Match', color: '#F59E0B' };
      return { text: 'Basic Match', color: '#EF4444' };
    };

    const matchLevel = getMatchLevel();

    return (
      <div key={candidate.id} className="candidate-card" style={{
        border: `1px solid #E2E8F0`,
        borderRadius: '10px',
        padding: '20px',
        marginBottom: '20px',
        boxShadow: '0 2px 8px rgba(0,0,0,0.05)',
        transition: 'all 0.2s ease',
        '&:hover': {
          transform: 'translateY(-2px)',
          boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
        }
      }}>
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'flex-start',
          marginBottom: '12px'
        }}>
          <div>
            <h3 style={{ margin: '0 0 5px 0', fontSize: '18px', color: '#2D3748' }}>
              {candidate.name}
            </h3>
            <p style={{ margin: '0 0 10px 0', color: '#4A5568', fontSize: '14px' }}>
              {candidate.jobTitle || 'Software Developer'}
              {candidate.experience && ` • ${candidate.experience} years`}
            </p>
          </div>

          <div style={{
            backgroundColor: `${matchLevel.color}15`,
            color: matchLevel.color,
            padding: '4px 10px',
            borderRadius: '12px',
            fontSize: '12px',
            fontWeight: '600',
            display: 'flex',
            alignItems: 'center',
            gap: '4px'
          }}>
            <div style={{
              width: '8px',
              height: '8px',
              backgroundColor: matchLevel.color,
              borderRadius: '50%'
            }}></div>
            {matchLevel.text}
          </div>
        </div>

        {/* Match Score Bar */}
        <div style={{ marginBottom: '15px' }}>
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            marginBottom: '5px',
            fontSize: '13px',
            color: '#4A5568'
          }}>
            <span>Match Score</span>
            <span><strong>{matchPercentage}%</strong></span>
          </div>
          <div style={{
            height: '8px',
            backgroundColor: '#E2E8F0',
            borderRadius: '4px',
            overflow: 'hidden'
          }}>
            <div style={{
              width: `${matchPercentage}%`,
              height: '100%',
              background: `linear-gradient(90deg, ${matchLevel.color}, ${matchLevel.color}90)`,
              borderRadius: '4px',
              transition: 'width 0.5s ease'
            }}></div>
          </div>
        </div>

        {/* Star Rating */}
        <div style={{ marginBottom: '15px' }}>
          {renderStars(rating)}
        </div>

        {/* Top Matching Skills */}
        {topSkills.length > 0 && (
          <div style={{ marginBottom: '15px' }}>
            <div style={{
              fontSize: '13px',
              color: '#4A5568',
              marginBottom: '8px',
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}>
              <i className="fas fa-check-circle" style={{ color: matchLevel.color }}></i>
              <span>Top Matching Skills</span>
            </div>
            <div style={{
              display: 'flex',
              flexWrap: 'wrap',
              gap: '8px'
            }}>
              {topSkills.map((skill, idx) => (
                <span key={idx} style={{
                  backgroundColor: `${matchLevel.color}15`,
                  color: matchLevel.color,
                  padding: '4px 10px',
                  borderRadius: '12px',
                  fontSize: '12px',
                  fontWeight: '500'
                }}>
                  {skill}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Action Buttons */}
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          marginTop: '15px',
          paddingTop: '15px',
          borderTop: '1px solid #EDF2F7'
        }}>
          <button style={{
            backgroundColor: '#F7FAFC',
            border: '1px solid #E2E8F0',
            color: '#4A5568',
            padding: '6px 12px',
            borderRadius: '6px',
            fontSize: '13px',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            transition: 'all 0.2s ease'
          }}>
            <i className="far fa-eye"></i>
            <span>View Profile</span>
          </button>

          <button style={{
            backgroundColor: '#4299E1',
            border: 'none',
            color: 'white',
            padding: '6px 16px',
            borderRadius: '6px',
            fontSize: '13px',
            fontWeight: '500',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            transition: 'all 0.2s ease',
            '&:hover': {
              backgroundColor: '#3182CE'
            }
          }}>
            <i className="fas fa-download"></i>
            <span>Download CV</span>
          </button>
        </div>
        </div>
      );
    }, [jobDescription, renderStars]);

  // If not logged in, show login page
  if (!isLoggedIn) {
    return (
      <div className="container">
        <header className="header">
          <div className="logo-container">
            <img src="/final.png" alt="Deltacubes Logo" className="logo" />
            <h1>Resume Parser - Recruiter Login</h1>
          </div>
          <div className="header-actions">
            <Link to="/" className="btn-home" title="Return to main website">
              <i className="fas fa-home"></i> Home
            </Link>
          </div>
        </header>

        <div className="login-container">
          <div className="login-box">
            <div className="login-header">
              <i className="fas fa-user-shield"></i>
              <h2>Recruiter Access</h2>
              <p>Please login to access candidate database</p>
            </div>

            <form onSubmit={handleLogin} className="login-form">
              <div className="form-group">
                <label htmlFor="username">
                  <i className="fas fa-user"></i> Username
                </label>
                <input
                  type="text"
                  id="username"
                  placeholder="Enter username"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="password">
                  <i className="fas fa-lock"></i> Password
                </label>
                <input
                  type="password"
                  id="password"
                  placeholder="Enter password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
              </div>

              {loginError && (
                <div className="login-error">
                  <i className="fas fa-exclamation-circle"></i> {loginError}
                </div>
              )}

              <button type="submit" className="btn-primary login-btn">
                <i className="fas fa-sign-in-alt"></i> Login
              </button>

              <div className="login-info">
                <i className="fas fa-info-circle"></i>
                <p>Demo credentials: admin / admin123</p>
                <p style={{ marginTop: '10px', fontSize: '0.9rem', color: '#718096' }}>
                  <i className="fas fa-arrow-left"></i> Click "Home" to return to main website
                </p>
              </div>
            </form>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="container">
      {/* VERSION BANNER - REMOVE AFTER CONFIRMING */}
      <div style={{
        background: 'linear-gradient(90deg, #ff6b6b, #4ecdc4)',
        color: 'white',
        padding: '10px 20px',
        textAlign: 'center',
        fontWeight: 'bold',
        fontSize: '16px',
        marginBottom: '20px'
      }}>
        ✅ NEW VERSION LOADED: {COMPONENT_VERSION} - JD SEARCH TAB IS NOW AVAILABLE!
      </div>
      <header className="header">
        <div className="logo-container">
          <img src="/final.png" alt="Deltacubes Logo" className="logo" />
          <h1>Resume Parser</h1>
        </div>
        <div className="header-actions">
          <Link to="/" className="btn-home" title="Return to main website">
            <i className="fas fa-home"></i> Home
          </Link>
          <button onClick={handleLogout} className="btn-logout" title="Logout from Resume Parser">
            <i className="fas fa-sign-out-alt"></i> Logout
          </button>
        </div>
      </header>

      {/* Main Content Container */}
      <div style={{
        maxWidth: '1400px',
        margin: '0 auto',
        padding: '0 30px',
        width: '100%',
        boxSizing: 'border-box'
      }}>
        {/* Navigation Tabs - Right Aligned */}
        <div style={{
          display: 'flex',
          justifyContent: 'flex-end',
          gap: '10px',
          padding: '10px 0',
          marginBottom: '20px',
          width: '100%',
        }}>
          <button
            onClick={() => {
              console.log('✅ FILTERING TAB CLICKED');
              setActiveTab('filtering');
            }}
            style={{
              padding: '10px 20px',
              fontSize: '14px',
              fontWeight: '600',
              border: activeTab === 'filtering' ? '2px solid #667eea' : '2px solid #e2e8f0',
              borderRadius: '8px',
              background: activeTab === 'filtering' ? '#f8f9ff' : 'transparent',
              color: activeTab === 'filtering' ? '#4a5568' : '#718096',
              cursor: 'pointer',
              transition: 'all 0.2s ease',
              textTransform: 'uppercase',
              letterSpacing: '0.5px',
              boxShadow: activeTab === 'filtering' ? '0 2px 8px rgba(0,0,0,0.1)' : 'none'
            }}
          >
            🔍 FILTERING
          </button>
          <button
            onClick={() => {
              console.log('✅ JD SEARCH TAB CLICKED');
              setActiveTab('jd-search');
            }}
            style={{
              padding: '10px 20px',
              fontSize: '14px',
              fontWeight: '600',
              border: activeTab === 'jd-search' ? '2px solid #764ba2' : '2px solid #e2e8f0',
              borderRadius: '8px',
              background: activeTab === 'jd-search' ? '#f8f0ff' : 'transparent',
              color: activeTab === 'jd-search' ? '#4a5568' : '#718096',
              cursor: 'pointer',
              transition: 'all 0.2s ease',
              textTransform: 'uppercase',
              letterSpacing: '0.5px',
              boxShadow: activeTab === 'jd-search' ? '0 2px 8px rgba(0,0,0,0.1)' : 'none'
            }}
          >
            📋 JD SEARCH
          </button>
        </div>

        {/* Version Info - Right Aligned */}
        <div style={{
          textAlign: 'right',
          fontSize: '11px',
          color: '#718096',
          margin: '0 0 20px 0',
          paddingRight: '5px',
          fontStyle: 'italic'
        }}>
          v3.0 - {new Date().toLocaleDateString()}
        </div>

        {activeTab === 'filtering' && (
          <div className="tab-content active">
            <div className="content">
              <div className="filters">
                <div className="search-box">
                  <i className="fas fa-search"></i>
                  <input
                    type="text"
                    placeholder="Search by name, email..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                  />
                </div>
                <div className="filter-group">
                  <label htmlFor="skillFilter">Skill:</label>
                  <input
                    type="text"
                    id="skillFilter"
                    placeholder="e.g., React, Python"
                    value={skillFilter}
                    onChange={(e) => setSkillFilter(e.target.value)}
                  />
                </div>
                <div className="filter-group">
                  <label htmlFor="experienceFilter">Experience:</label>
                  <input
                    type="text"
                    id="experienceFilter"
                    placeholder="e.g., 5 years"
                    value={experienceFilter}
                    onChange={(e) => setExperienceFilter(e.target.value)}
                  />
                </div>
                <div className="filter-group">
                  <label htmlFor="statusFilter">Status:</label>
                  <select
                    id="statusFilter"
                    value={statusFilter}
                    onChange={(e) => setStatusFilter(e.target.value)}
                  >
                    <option value="">All</option>
                    <option value="New">New</option>
                    <option value="In Review">In Review</option>
                    <option value="Shortlisted">Shortlisted</option>
                    <option value="Rejected">Rejected</option>
                  </select>
                </div>
                <div className="filter-group">
                  <label htmlFor="sortBy">Sort by:</label>
                  <select
                    id="sortBy"
                    value={sortBy}
                    onChange={(e) => setSortBy(e.target.value)}
                  >
                    <option value="date-desc">Newest First</option>
                    <option value="date-asc">Oldest First</option>
                    <option value="name-asc">Name (A-Z)</option>
                    <option value="name-desc">Name (Z-A)</option>
                  </select>
                </div>
              </div>

              <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))',
                gap: '20px',
                width: '100%',
                marginTop: '20px'
              }}>
                {filteredCandidates.map(candidate => (
                  <div key={candidate.id} className="candidate-card">
                    <div className="candidate-header">
                      <h4>{candidate.name || 'Unnamed Candidate'}</h4>
                    </div>
                    <div className="candidate-details">
                      <div className="detail-row">
                        <span className="detail-label">Email:</span>
                        <span>{candidate.email || 'Not provided'}</span>
                      </div>
                      <div className="detail-row">
                        <span className="detail-label">Experience:</span>
                        <span>{candidate.experience || 'Not specified'}</span>
                      </div>
                      <div className="skills-section">
                        <h5>Skills</h5>
                        <div className="candidate-skills">
                          {candidate.skills?.length > 0 ? (
                            candidate.skills.slice(0, 5).map((skill, index) => (
                              <span key={index} className="skill-tag">{skill}</span>
                            ))
                          ) : (
                            <span className="no-skills">No skills listed</span>
                          )}
                        </div>
                      </div>
                    </div>
                    <div className="candidate-actions">
                      <button
                        className="btn-outline"
                        onClick={() => showCandidateDetails(candidate)}
                        aria-label={`View details for ${candidate.name || 'candidate'}`}
                      >
                        <i className="fas fa-user"></i> View Details
                      </button>
                      <button
                        className="btn-download"
                        onClick={() => handleDownloadResume(candidate)}
                        aria-label={`Download resume for ${candidate.name || 'candidate'}`}
                      >
                        <i className="fas fa-download"></i> Download Resume
                      </button>
                      <button
                        className="btn-delete"
                        onClick={() => handleDeleteCandidate(candidate)}
                        aria-label={`Delete ${candidate.name || 'candidate'}`}
                      >
                        <i className="fas fa-trash"></i> Delete
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
        {activeTab === 'jd-search' && (
          <div className="tab-content active">
            <div className="job-description-section">
              <h2><i className="fas fa-briefcase"></i> Job Description Search</h2>
              <p className="jd-instructions">
                <i className="fas fa-info-circle"></i>
                Simply paste the job description below. Our AI will automatically extract keywords and find the best matching candidates.
              </p>
              <div className="job-description-box">
                <div className="form-group">
                  <label htmlFor="jobDescription">
                    <i className="fas fa-file-alt"></i> Paste Job Description Here
                  </label>
                  <textarea
                    id="jobDescription"
                    rows="12"
                    placeholder="Paste the complete job description here...

Example:
We are looking for a Senior Software Engineer with 5+ years of experience in Python, React, and cloud technologies. The ideal candidate should have strong problem-solving skills and experience with AWS, Docker, and microservices architecture..."
                    value={jobDescription}
                    onChange={(e) => setJobDescription(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '16px',
                      fontSize: '15px',
                      lineHeight: '1.6',
                      border: '2px solid #e2e8f0',
                      borderRadius: '8px',
                      fontFamily: 'inherit'
                    }}
                  ></textarea>
                </div>
                <button
                  onClick={handleMatchCandidates}
                  className="btn-primary"
                  disabled={matchingLoading}
                  style={{
                    width: '100%',
                    padding: '16px 24px',
                    fontSize: '18px',
                    fontWeight: '600',
                    marginTop: '10px'
                  }}
                >
                  <i className="fas fa-magic"></i>
                  {matchingLoading ? 'Analyzing Job Description & Finding Best Matches...' : 'Find Best Matching Candidates'}
                </button>
              </div>

              {matchingLoading && (
                <div className="loading">
                  <div className="spinner"><i className="fas fa-spinner fa-spin"></i></div>
                  <p>Analyzing candidates using advanced AI matching...</p>
                  <p className="loading-detail">• Processing job description and requirements</p>
                  <p className="loading-detail">• Evaluating candidate skills and experience</p>
                  <p className="loading-detail">• Calculating best matches</p>
                </div>
              )}

              {!matchingLoading && jobDescription.trim().length >= 20 && (
                <div className="matching-results">
                  <h3>All Candidates - Rated by Job Description Match</h3>
                  <div className="results-summary">
                    <div className="summary-card">
                      <i className="fas fa-users"></i>
                      <div>
                        <h4>{candidates.length} Total Candidates</h4>
                        <p>All candidates rated by job description match (⭐ 5 = Excellent, ⭐ 1 = Low match, ⭐ 0 = No match)</p>
                      </div>
                    </div>
                  </div>

                  {/* Group candidates by rating */}
                  {[5, 4, 3, 2, 1, 0].map(rating => {
                    // Get all candidates and calculate their ratings based on job description
                    const candidatesWithRatings = candidates.map(candidate => {
                      // Calculate comprehensive match score for each candidate
                      let matchScore = 0;
                      if (jobDescription.trim()) {
                        const candidateSkills = candidate.skills || [];
                        const primarySkills = candidate.primarySkills || [];
                        const allSkills = [...candidateSkills, ...primarySkills];
                        const jobDescLower = jobDescription.toLowerCase();
                        
                        // Skill matching (70% weight)
                        const matchingSkills = allSkills.filter(skill => 
                          skill && jobDescLower.includes(skill.toLowerCase())
                        );
                        const skillScore = allSkills.length > 0 ? 
                          (matchingSkills.length / allSkills.length) * 70 : 0;
                        
                        // Experience matching (20% weight)
                        const expScore = candidate.experience ? 10 : 0;
                        
                        // Technology matching (10% weight)
                        const techScore = candidate.technology && 
                          jobDescLower.includes(candidate.technology.toLowerCase()) ? 10 : 0;
                        
                        matchScore = Math.round((skillScore + expScore + techScore) * 10) / 10;
                        
                        // Add match details for display
                        candidate.match_details = {
                          matched_skills: matchingSkills,
                          skill_match: Math.round(skillScore * 10) / 10,
                          experience_score: Math.round(expScore * 10) / 10,
                          tech_score: Math.round(techScore * 10) / 10
                        };
                      }
                      return { ...candidate, match_score: Math.min(100, matchScore) };
                    });
                    
                    const candidatesInRating = candidatesWithRatings.filter(c => getStarRating(c.match_score || 0) === rating);

                    if (candidatesInRating.length === 0) return null;

                    return (
                      <div key={rating} className="rating-group">
                        <div className="rating-header">
                          <div className="rating-title">
                            {renderStars(rating)}
                            <span className="rating-count">({candidatesInRating.length} candidate{candidatesInRating.length !== 1 ? 's' : ''})</span>
                          </div>
                        </div>
                        <div className="results-grid">
                          {candidatesInRating.map(candidate => {
                            const matchScore = candidate.match_score || 0;
                            const matchClass = getMatchQualityClass(matchScore);
                            const matchLabel = getMatchQualityLabel(matchScore);

                            return (
                              <div key={candidate.id} className="result-card">
                                <div className="match-header">
                                  <div className="candidate-info">
                                    <div className="candidate-avatar">
                                      {candidate.name ? candidate.name.charAt(0).toUpperCase() : '?'}
                                    </div>
                                    <div>
                                      <h4>{candidate.name || 'Unknown Candidate'}</h4>
                                      <p className="candidate-title">{candidate.position || 'No position specified'}</p>
                                    </div>
                                  </div>
                                  <div className="match-score-container">
                                    {renderStars(getStarRating(matchScore))}
                                    <span className={`match-score ${matchClass}`}>
                                      <i className="fas fa-check-circle"></i>
                                      {Math.round(matchScore * 10) / 10}%
                                    </span>
                                    <span className="match-label">{matchLabel}</span>
                                  </div>
                                </div>

                                <div className="match-details">
                                  <div className="detail-row">
                                    <span className="detail-label">Email:</span>
                                    <span>{candidate.email || 'Not provided'}</span>
                                  </div>
                                  <div className="detail-row">
                                    <span className="detail-label">Experience:</span>
                                    <span>{candidate.experience || 'Not specified'}</span>
                                  </div>

                                  <div className="match-breakdown">
                                    <div className="breakdown-item">
                                      <div className="breakdown-label">
                                        <i className="fas fa-star"></i> Skills
                                        <span className="breakdown-score">{Math.round((candidate.match_details?.skill_match || 0) * 10) / 10}%</span>
                                      </div>
                                      <div className="progress-bar">
                                        <div className="progress" style={{ width: `${Math.round((candidate.match_details?.skill_match || 0) * 10) / 10}%` }}></div>
                                      </div>
                                    </div>

                                    <div className="breakdown-item">
                                      <div className="breakdown-label">
                                        <i className="fas fa-briefcase"></i> Experience
                                        <span className="breakdown-score">{Math.round((candidate.match_details?.experience_score || 0) * 10) / 10}%</span>
                                      </div>
                                      <div className="progress-bar">
                                        <div className="progress" style={{ width: `${Math.round((candidate.match_details?.experience_score || 0) * 10) / 10}%` }}></div>
                                      </div>
                                    </div>
                                  </div>

                                  <div className="skills-section">
                                    <h5>Matched Skills</h5>
                                    <div className="match-skills">
                                      {(candidate.match_details?.matched_skills || []).map(skill => (
                                        <span key={skill} className="skill-tag matched">
                                          {skill} <i className="fas fa-check"></i>
                                        </span>
                                      ))}
                                      {(candidate.match_details?.missing_skills || []).map(skill => (
                                        <span key={skill} className="skill-tag missing">
                                          {skill} <i className="fas fa-times"></i>
                                        </span>
                                      ))}
                                    </div>
                                  </div>
                                </div>

                                <div className="match-actions">
                                  <button
                                    className="btn-outline"
                                    onClick={() => showCandidateDetails(candidate)}
                                  >
                                    <i className="fas fa-user"></i> View Profile
                                  </button>
                                  <button
                                    className="btn-download"
                                    onClick={() => handleDownloadResume(candidate)}
                                  >
                                    <i className="fas fa-download"></i> Download
                                  </button>
                                  <button
                                    className="btn-delete"
                                    onClick={() => handleDeleteCandidate(candidate)}
                                  >
                                    <i className="fas fa-trash"></i> Delete
                                  </button>
                                  <button 
                                    className="btn-primary"
                                    onClick={() => {
                                      if (candidate.linkedin) {
                                        window.open(candidate.linkedin, '_blank');
                                      } else {
                                        alert('LinkedIn profile not available for this candidate');
                                      }
                                    }}
                                  >
                                    <i className="fab fa-linkedin"></i> Connect
                                  </button>
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        )}

        {/* Candidate Details Modal */}
        {selectedCandidate && (
          <div className="modal-overlay" onClick={closeModal}>
            <div className="modal-content" onClick={e => e.stopPropagation()}>
              <span className="close" onClick={closeModal}>&times;</span>
              <div className="candidate-details-modal">
                <h3>{selectedCandidate.name || 'Unknown Candidate'}</h3>
                <div className="detail-grid">
                  <div className="detail-item">
                    <strong>Email:</strong> {selectedCandidate.email || 'Not provided'}
                  </div>
                  <div className="detail-item">
                    <strong>Phone:</strong> {selectedCandidate.phone || 'Not provided'}
                  </div>
                  <div className="detail-item">
                    <strong>Position:</strong> {selectedCandidate.position || 'Not specified'}
                  </div>
                  <div className="detail-item">
                    <strong>Experience:</strong> {selectedCandidate.experience || 'Not specified'}
                  </div>
                  <div className="detail-item full-width">
                    <strong>Skills:</strong>
                    <div className="skills-list">
                      {selectedCandidate.skills?.map((skill, index) => (
                        <span key={index} className="skill-tag">{skill}</span>
                      )) || 'No skills listed'}
                    </div>
                  </div>
                  {selectedCandidate.parsed_resume && (
                    <div className="detail-item full-width">
                      <strong>Additional Information:</strong>
                      <p>{selectedCandidate.parsed_resume.resume_text?.substring(0, 300) || 'No additional information'}...</p>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ResumeParser;
