import React from 'react';
import './Services.css';

const Services = () => {
  const services = [
    {
      icon: 'fas fa-code',
      title: 'Tech Stack',
      description: 'Cutting-edge technology solutions tailored to your business needs.'
    },
    {
      icon: 'fas fa-industry',
      title: 'Industries',
      description: 'Specialized solutions across multiple industry verticals.'
    },
    {
      icon: 'fas fa-building',
      title: 'About Us',
      description: 'Learn more about our mission and values.'
    },
    {
      icon: 'fas fa-graduation-cap',
      title: 'Corporate Trainings',
      description: 'Professional development and training programs.'
    },
    {
      icon: 'fas fa-book',
      title: 'Case Studies',
      description: 'Real-world success stories and implementations.'
    },
    {
      icon: 'fas fa-tools',
      title: 'Resources',
      description: 'Tools and resources to accelerate your growth.'
    }
  ];

  return (
    <section id="services" className="services">
      <div className="container">
        <h2 className="section-title">Our Services</h2>
        <div className="services-grid">
          {services.map((service, index) => (
            <div key={index} className="service-card">
              <i className={`${service.icon} service-icon`}></i>
              <h3>{service.title}</h3>
              <p>{service.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};

export default Services;
