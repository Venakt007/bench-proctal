import React from 'react';
import './Footer.css';

const Footer = () => {
  return (
    <footer className="footer">
      <div className="footer-container">
        <div className="footer-content">
          <div className="footer-section">
            <div className="footer-logo">
              <img src="/final.png" alt="Deltacubes" className="logo" />
              <div className="logo-text">
                <h3>Deltacubes</h3>
                <p>Virtual IT Solutions</p>
              </div>
            </div>
            <p className="footer-description">
              Founded in 2016, Deltacubes is a new-age technology solutions provider driven by a team of innovators who believe in the disruptive power of emerging technologies.
            </p>
          </div>

          <div className="footer-section">
            <h4>Quick Links</h4>
            <ul className="footer-links">
              <li><a href="#home">Home</a></li>
              <li><a href="#services">Tech Stack</a></li>
              <li><a href="#industries">Industries</a></li>
              <li><a href="#company">About Us</a></li>
              <li><a href="#careers">Careers</a></li>
              <li><a href="#contact">Contact Us</a></li>
            </ul>
          </div>

          <div className="footer-section">
            <h4>Let's Connect</h4>
            <p className="connect-text">
              We're The Full Package. Reach Out And We'll See How We Can Help
            </p>
            <p className="contact-info">
              <strong>Email:</strong> support@deltacubes.us
            </p>
            <div className="social-links">
              <a href="/facebook" aria-label="Facebook">Facebook</a>
              <a href="/twitter" aria-label="Twitter">Twitter</a>
              <a href="/linkedin" aria-label="LinkedIn">LinkedIn</a>
              <a href="/instagram" aria-label="Instagram">Instagram</a>
            </div>
          </div>
        </div>

        <div className="footer-bottom">
          <p>&copy; 2024 Deltacubes. All rights reserved.</p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
