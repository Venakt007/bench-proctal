import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import './Header.css';

function Header() {
  const [isOpen, setIsOpen] = useState(false);

  const toggleMenu = () => {
    setIsOpen(!isOpen);
  };

  return (
    <header className="header">
      <div className="header-container">
        {/* Left side - Logo and Company Name */}
        <div className="left-section">
          <Link to="/" className="logo-container">
            <img src="/final.png" alt="Deltacubes Logo" className="logo-image" />
            <span className="company-name">Deltacubes</span>
          </Link>
        </div>

        {/* Right side - Navigation Links */}
        <nav className={`nav-menu ${isOpen ? 'active' : ''}`}>
          <ul className="nav-list">
            <li><Link to="/services">Services</Link></li>
            <li><Link to="/industries">Industries</Link></li>
            <li><Link to="/about">About Us</Link></li>
            <li><Link to="/case-studies">Case Studies</Link></li>
            <li><Link to="/resources">Resources</Link></li>
            <li><Link to="/contact">Contact Us</Link></li>
            <li><Link to="/careers">Careers</Link></li>
            <li><Link to="/resume-parser" className="resume-link">Resume Parser</Link></li>
          </ul>
        </nav>

        <div className={`hamburger ${isOpen ? 'active' : ''}`} onClick={toggleMenu}>
          <span></span>
          <span></span>
          <span></span>
        </div>
      </div>
    </header>
  );
}

export default Header;
