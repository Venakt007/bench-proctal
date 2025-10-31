import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import './App.css';
import Header from './components/Header';
import Hero from './components/Hero';
import Services from './components/Services';
import Careers from './components/Careers';
import Footer from './components/Footer';
import ResumeParser from './components/ResumeParser';

function HomePage() {
  const scrollToSection = (sectionId) => {
    const element = document.getElementById(sectionId);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth' });
    }
  };

  return (
    <div className="App">
      <Header />
      <Hero scrollToSection={scrollToSection} />
      <Services />
      <Careers />
      <Footer />
    </div>
  );
}

function App() {
  return (
    <Router>
      <div className="App">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/resume-parser" element={<ResumeParser />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
