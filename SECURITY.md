# Security Policy

## Supported Versions

We actively support the following versions with security updates:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

We take security vulnerabilities seriously. If you discover a security vulnerability in the Deltacubes Recruitment Portal, please report it responsibly.

### How to Report

1. **DO NOT** create a public GitHub issue for security vulnerabilities
2. **Email us directly** at: security@deltacubes.com
3. **Include the following information**:
   - Description of the vulnerability
   - Steps to reproduce the issue
   - Potential impact
   - Suggested fix (if you have one)

### What to Expect

- **Acknowledgment**: We will acknowledge receipt of your report within 48 hours
- **Initial Assessment**: We will provide an initial assessment within 5 business days
- **Updates**: We will keep you informed of our progress
- **Resolution**: We aim to resolve critical vulnerabilities within 30 days
- **Credit**: We will credit you in our security advisories (unless you prefer to remain anonymous)

### Security Best Practices

When using this application:

#### For Developers
- Keep all dependencies up to date
- Use environment variables for sensitive configuration
- Validate all user inputs
- Implement proper authentication and authorization
- Use HTTPS in production
- Regularly audit your code for security issues

#### For Deployment
- Use strong passwords for admin accounts
- Enable SSL/TLS certificates
- Regularly backup your data
- Monitor application logs for suspicious activity
- Keep your server and dependencies updated
- Implement rate limiting for API endpoints

### Known Security Considerations

#### Current Implementation
- **File Uploads**: Limited to specific file types and sizes
- **Input Validation**: All form inputs are validated
- **Authentication**: Simple admin authentication (consider upgrading for production)
- **Data Storage**: JSON file-based (consider database for production)

#### Recommended Improvements for Production
- Implement proper user authentication and authorization
- Use a proper database with encryption at rest
- Add rate limiting and DDoS protection
- Implement audit logging
- Add input sanitization for XSS prevention
- Use secure session management

### Security Headers

The application implements the following security headers:

```
X-Content-Type-Options: nosniff
X-Frame-Options: SAMEORIGIN
X-XSS-Protection: 1; mode=block
Content-Security-Policy: default-src 'self'
```

### Vulnerability Disclosure Timeline

1. **Day 0**: Vulnerability reported
2. **Day 1-2**: Acknowledgment sent
3. **Day 3-7**: Initial assessment and triage
4. **Day 8-30**: Development and testing of fix
5. **Day 31**: Security update released
6. **Day 32**: Public disclosure (if appropriate)

### Bug Bounty

Currently, we do not offer a formal bug bounty program. However, we greatly appreciate security researchers who help us improve the security of our application and will acknowledge their contributions.

### Contact

For security-related questions or concerns:
- **Email**: security@deltacubes.com
- **PGP Key**: Available upon request

For general questions about the project:
- **GitHub Issues**: For non-security related bugs and features
- **Email**: support@deltacubes.com

Thank you for helping keep Deltacubes Recruitment Portal secure!