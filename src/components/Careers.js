import React, { useState } from 'react';
import './Careers.css';

const Careers = () => {
  const [formData, setFormData] = useState({
    firstName: '',
    lastName: '',
    email: '',
    phone: '',
    linkedin: '',
    position: '',
    experience: '',
    technology: '',
    primarySkills: '',
    secondarySkills: '',
    location: '',
    resume: null,
    idProof: null,
    consent: false
  });

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitMessage, setSubmitMessage] = useState('');

  const handleInputChange = (e) => {
    const { name, value, type, checked, files } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : type === 'file' ? files[0] : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);
    setSubmitMessage('');

    try {
      const formDataToSend = new FormData();

      // Add all form fields to FormData
      console.log('=== FRONTEND FORM DATA ===');
      Object.keys(formData).forEach(key => {
        console.log(`${key}:`, formData[key]);
        if ((key === 'resume' || key === 'idProof') && formData[key]) {
          formDataToSend.append(key, formData[key]);
        } else if (key !== 'resume' && key !== 'idProof') {
          formDataToSend.append(key, formData[key]);
        }
      });
      console.log('=== END FRONTEND FORM DATA ===');

      // Add timestamp
      formDataToSend.append('submissionDate', new Date().toISOString());

      const response = await fetch('/api/careers/apply', {
        method: 'POST',
        body: formDataToSend
      });

      if (response.ok) {
        setSubmitMessage('Application submitted successfully! We will contact you soon.');
        setFormData({
          firstName: '',
          lastName: '',
          email: '',
          phone: '',
          linkedin: '',
          position: '',
          experience: '',
          primarySkills: '',
          secondarySkills: '',
          technology: '',
          location: '',
          resume: null,
          idProof: null,
          consent: false
        });
      } else {
        const errorData = await response.json().catch(() => ({}));
        console.error('Server response:', response.status, errorData);
        throw new Error(errorData.error || `Server error: ${response.status}`);
      }
    } catch (error) {
      console.error('Error submitting application:', error);
      setSubmitMessage(`Failed to submit application: ${error.message}`);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <section id="careers" className="careers">
      <div className="container">
        <h2 className="section-title">Join Our Team</h2>
        <p className="section-subtitle">We're looking for talented individuals to join our innovative team</p>

        <div className="career-form-container">
          <form onSubmit={handleSubmit} className="candidate-form">
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="firstName">First Name *</label>
                <input
                  type="text"
                  id="firstName"
                  name="firstName"
                  value={formData.firstName}
                  onChange={handleInputChange}
                  required
                />
              </div>
              <div className="form-group">
                <label htmlFor="lastName">Last Name *</label>
                <input
                  type="text"
                  id="lastName"
                  name="lastName"
                  value={formData.lastName}
                  onChange={handleInputChange}
                  required
                />
              </div>
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="email">Email Address *</label>
                <input
                  type="email"
                  id="email"
                  name="email"
                  value={formData.email}
                  onChange={handleInputChange}
                  required
                />
              </div>
              <div className="form-group">
                <label htmlFor="phone">Contact Number *</label>
                <input
                  type="tel"
                  id="phone"
                  name="phone"
                  value={formData.phone}
                  onChange={handleInputChange}
                  required
                />
              </div>
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="linkedin">LinkedIn Profile</label>
                <input
                  type="url"
                  id="linkedin"
                  name="linkedin"
                  value={formData.linkedin}
                  onChange={handleInputChange}
                  placeholder="https://linkedin.com/in/yourprofile"
                />
              </div>
              <div className="form-group">
                <label htmlFor="location">Location *</label>
                <input
                  type="text"
                  id="location"
                  name="location"
                  value={formData.location}
                  onChange={handleInputChange}
                  placeholder="City, State/Country"
                  required
                />
              </div>
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="position">Position Applied For *</label>
                <select
                  id="position"
                  name="position"
                  value={formData.position}
                  onChange={handleInputChange}
                  required
                >
                  <option value="">Select Position</option>
                  <option value="Software Developer">Software Developer</option>
                  <option value="Data Scientist">Data Scientist</option>
                  <option value="UI/UX Designer">UI/UX Designer</option>
                  <option value="Project Manager">Project Manager</option>
                  <option value="DevOps Engineer">DevOps Engineer</option>
                  <option value="Business Analyst">Business Analyst</option>
                  <option value="Other">Other</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="experience">Years of Experience *</label>
                <select
                  id="experience"
                  name="experience"
                  value={formData.experience}
                  onChange={handleInputChange}
                  required
                >
                  <option value="">Select Experience</option>
                  <option value="0-1">0-1 years</option>
                  <option value="2-3">2-3 years</option>
                  <option value="4-6">4-6 years</option>
                  <option value="7-10">7-10 years</option>
                  <option value="10+">10+ years</option>
                </select>
              </div>
            </div>

            <div className="form-group">
              <label htmlFor="technology">Technology/Domain *</label>
              <select
                id="technology"
                name="technology"
                value={formData.technology}
                onChange={handleInputChange}
                required
              >
                <option value="">Select Technology</option>
                <option value="Frontend Development">Frontend Development</option>
                <option value="Backend Development">Backend Development</option>
                <option value="Full Stack Development">Full Stack Development</option>
                <option value="Mobile Development">Mobile Development</option>
                <option value="Data Science & Analytics">Data Science & Analytics</option>
                <option value="Machine Learning/AI">Machine Learning/AI</option>
                <option value="DevOps & Cloud">DevOps & Cloud</option>
                <option value="Cybersecurity">Cybersecurity</option>
                <option value="Database Administration">Database Administration</option>
                <option value="Quality Assurance">Quality Assurance</option>
                <option value="UI/UX Design">UI/UX Design</option>
                <option value="Project Management">Project Management</option>
                <option value="Other">Other</option>
              </select>
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="primarySkills">Primary Skills *</label>
                <textarea
                  id="primarySkills"
                  name="primarySkills"
                  rows="3"
                  value={formData.primarySkills}
                  onChange={handleInputChange}
                  placeholder="List your core/primary skills (e.g., JavaScript, Python, React)"
                  required
                ></textarea>
              </div>
              <div className="form-group">
                <label htmlFor="secondarySkills">Secondary Skills</label>
                <textarea
                  id="secondarySkills"
                  name="secondarySkills"
                  rows="3"
                  value={formData.secondarySkills}
                  onChange={handleInputChange}
                  placeholder="List your secondary/additional skills (e.g., Docker, AWS, Git)"
                ></textarea>
              </div>
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="resume">Attach Resume *</label>
                <input
                  type="file"
                  id="resume"
                  name="resume"
                  accept=".pdf,.doc,.docx"
                  onChange={handleInputChange}
                  required
                />
                <small>Accepted formats: PDF, DOC, DOCX (Max 5MB)</small>
              </div>
              <div className="form-group">
                <label htmlFor="idProof">ID Proof</label>
                <input
                  type="file"
                  id="idProof"
                  name="idProof"
                  accept=".pdf,.jpg,.jpeg,.png"
                  onChange={handleInputChange}
                />
                <small>Accepted formats: PDF, JPG, PNG (Max 2MB)</small>
              </div>
            </div>

            <div className="form-group checkbox-group">
              <input
                type="checkbox"
                id="consent"
                name="consent"
                checked={formData.consent}
                onChange={handleInputChange}
                required
              />
              <label htmlFor="consent">
                I consent to the processing of my personal data for recruitment purposes *
              </label>
            </div>

            {submitMessage && (
              <div className={`submit-message ${submitMessage.includes('successfully') ? 'success' : 'error'}`}>
                {submitMessage}
              </div>
            )}

            <button type="submit" className="submit-btn" disabled={isSubmitting}>
              <i className="fas fa-paper-plane"></i>
              {isSubmitting ? 'Submitting...' : 'Submit Application'}
            </button>
          </form>
        </div>
      </div>
    </section>
  );
};

export default Careers;
