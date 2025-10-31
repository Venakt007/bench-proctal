import React from 'react';
import './Hero.css';

const Hero = ({ scrollToSection }) => {
  return (
    <section id="home" className="hero">
      <div className="hero-container">
        <div className="hero-content">
          <h1 className="hero-title">Innovate Transform Accelerate</h1>
          <p className="hero-subtitle">Your trusted global partner for Digital Innovation & Talent Acceleration.</p>
          <p className="hero-description">AI-powered solutions for the future of business.</p>
          <button className="cta-button" onClick={() => scrollToSection('careers')}>
            Let's Collaborate
          </button>
        </div>
        <div className="hero-image">
          <div className="tech-graphic">
            <i className="fas fa-brain tech-icon"></i>
            <div className="tech-particles"></div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default Hero;
