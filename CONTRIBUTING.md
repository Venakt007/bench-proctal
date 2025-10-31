# Contributing to Deltacubes Recruitment Portal

Thank you for your interest in contributing to the Deltacubes Recruitment Portal! This document provides guidelines and information for contributors.

## 🤝 How to Contribute

### Reporting Issues
1. **Search existing issues** first to avoid duplicates
2. **Use issue templates** when available
3. **Provide detailed information**:
   - Steps to reproduce
   - Expected vs actual behavior
   - Screenshots if applicable
   - Environment details (OS, browser, versions)

### Suggesting Features
1. **Check the roadmap** in README.md
2. **Open a feature request** with:
   - Clear description of the feature
   - Use cases and benefits
   - Possible implementation approach

### Code Contributions

#### Development Setup
```bash
# Fork and clone the repository
git clone https://github.com/yourusername/deltacubes-recruitment-portal.git
cd deltacubes-recruitment-portal

# Install dependencies
npm install
cd backend && pip install -r requirements.txt

# Create feature branch
git checkout -b feature/your-feature-name
```

#### Development Workflow
1. **Create a feature branch** from `main`
2. **Make your changes** following code standards
3. **Test thoroughly** - both frontend and backend
4. **Commit with clear messages** using conventional commits
5. **Push to your fork** and create a Pull Request

#### Code Standards

##### Frontend (React)
- Use functional components with hooks
- Follow ESLint configuration
- Use meaningful component and variable names
- Add comments for complex logic
- Ensure responsive design

##### Backend (Flask)
- Follow PEP 8 style guide
- Use type hints where appropriate
- Add docstrings for functions and classes
- Handle errors gracefully
- Validate all inputs

##### Commit Messages
Use conventional commit format:
```
type(scope): description

feat(parser): add LinkedIn profile extraction
fix(api): resolve candidate deletion issue
docs(readme): update installation instructions
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

## 🧪 Testing

### Before Submitting PR
- [ ] Frontend loads without errors
- [ ] All existing features work
- [ ] New features work as expected
- [ ] No console errors or warnings
- [ ] Responsive design maintained
- [ ] API endpoints respond correctly
- [ ] File uploads work
- [ ] Resume parsing functions

### Manual Testing Checklist
- [ ] Main website navigation
- [ ] Job application form submission
- [ ] Resume Parser login
- [ ] Candidate search and filtering
- [ ] AI job matching
- [ ] File downloads
- [ ] LinkedIn integration
- [ ] Mobile responsiveness

## 📝 Pull Request Process

### PR Requirements
1. **Clear title and description**
2. **Link related issues** using keywords (fixes #123)
3. **Include screenshots** for UI changes
4. **Update documentation** if needed
5. **Test on multiple browsers** if applicable

### PR Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tested locally
- [ ] All existing features work
- [ ] New features work as expected

## Screenshots (if applicable)
Add screenshots here

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No new warnings or errors
```

### Review Process
1. **Automated checks** must pass
2. **Code review** by maintainers
3. **Testing** by reviewers
4. **Approval** required before merge
5. **Squash and merge** preferred

## 🏗️ Architecture Guidelines

### Frontend Structure
```
src/
├── components/          # Reusable UI components
├── pages/              # Page-level components
├── hooks/              # Custom React hooks
├── utils/              # Utility functions
├── styles/             # Global styles
└── constants/          # Application constants
```

### Backend Structure
```
backend/
├── app.py              # Main Flask application
├── models/             # Data models
├── services/           # Business logic
├── utils/              # Utility functions
├── config/             # Configuration files
└── tests/              # Test files
```

### API Design
- Use RESTful conventions
- Consistent error responses
- Proper HTTP status codes
- Input validation
- Rate limiting considerations

## 🔒 Security Guidelines

### Frontend Security
- Sanitize all user inputs
- Use HTTPS in production
- Implement proper authentication
- Avoid exposing sensitive data

### Backend Security
- Validate all inputs
- Use parameterized queries
- Implement proper file upload restrictions
- Handle errors without exposing system details
- Use environment variables for secrets

## 📚 Documentation

### Code Documentation
- Add JSDoc comments for complex functions
- Use Python docstrings
- Include usage examples
- Document API endpoints

### README Updates
- Update feature lists
- Add new configuration options
- Include new dependencies
- Update installation instructions

## 🎯 Areas for Contribution

### High Priority
- [ ] Database migration (JSON to PostgreSQL)
- [ ] Email notifications
- [ ] Advanced search filters
- [ ] Performance optimizations
- [ ] Mobile app development

### Medium Priority
- [ ] Bulk import/export
- [ ] Advanced analytics
- [ ] Interview scheduling
- [ ] Multi-language support
- [ ] Integration tests

### Low Priority
- [ ] UI/UX improvements
- [ ] Documentation enhancements
- [ ] Code refactoring
- [ ] Additional file format support

## 🆘 Getting Help

### Resources
- **Documentation**: Check README.md and guides
- **Issues**: Search existing GitHub issues
- **Discussions**: Use GitHub Discussions for questions

### Contact
- **Email**: support@deltacubes.com
- **GitHub**: Create an issue for technical questions
- **Community**: Join our discussions

## 🏆 Recognition

Contributors will be:
- Listed in the README.md contributors section
- Mentioned in release notes
- Invited to join the core team (for significant contributions)

## 📋 Contributor License Agreement

By contributing to this project, you agree that:
1. Your contributions will be licensed under the MIT License
2. You have the right to submit the contributions
3. You grant the project maintainers the right to use your contributions

Thank you for contributing to Deltacubes Recruitment Portal! 🚀