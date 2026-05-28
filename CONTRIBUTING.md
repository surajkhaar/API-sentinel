# Contributing to API Sentinel

Thank you for your interest in contributing to API Sentinel! This document provides guidelines and instructions for contributing.

## Code of Conduct

We are committed to providing a welcoming and inspiring community for all. Please read and adhere to our Code of Conduct:

- Be respectful and inclusive
- Welcome new perspectives and ideas
- Focus on constructive criticism
- Report inappropriate behavior to the maintainers

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 15+
- Docker & Docker Compose (optional)
- Git

### Setting Up Development Environment

1. **Fork and Clone**
```bash
git clone https://github.com/yourusername/api-sentinel.git
cd api-sentinel
```

2. **Follow Setup Guide**

See [SETUP.md](./SETUP.md) for complete local development setup instructions.

## Development Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

Use descriptive branch names:
- `feature/api-keys` for new features
- `bugfix/auth-token-expiry` for bug fixes
- `docs/update-readme` for documentation
- `refactor/notification-service` for refactoring

### 2. Make Your Changes

Follow these principles:
- **One concern per commit**: Keep commits focused and atomic
- **Clear commit messages**: Use imperative mood ("Add feature" not "Added feature")
- **Code quality**: Follow PEP 8 (Python) and ESLint (JavaScript) standards
- **Tests**: Add tests for new functionality
- **Documentation**: Update docs if behavior changes

### 3. Run Tests and Linting

```bash
# Backend
cd backend
source .venv/bin/activate
pytest
flake8 app
black app

# Frontend
cd frontend
npm test
npm run lint
```

### 4. Commit and Push

```bash
git add .
git commit -m "feat: Add new monitoring feature"
git push origin feature/your-feature-name
```

### 5. Submit Pull Request

1. Go to GitHub repository
2. Click "New Pull Request"
3. Select your branch
4. Fill in PR template:
   - **Description**: What does this PR do?
   - **Related Issues**: Link any related issues
   - **Testing**: How to test this change?
   - **Checklist**: Run through the checklist

### 6. Address Feedback

- Respond to reviewer comments
- Make requested changes
- Push updates (same branch)
- Re-request review when ready

## Code Style Guidelines

### Backend (Python)

```python
# Follow PEP 8
# Use type hints where possible
# Maximum line length: 120 characters

def create_user(username: str, email: str) -> User:
    """Create a new user with validation."""
    if not is_valid_email(email):
        raise ValueError("Invalid email")
    
    user = User(username=username, email=email)
    db.add(user)
    db.commit()
    return user
```

Format with Black:
```bash
black app/
```

Check with Flake8:
```bash
flake8 app --max-line-length=120
```

### Frontend (JavaScript/React)

```javascript
// Use const/let, not var
// Arrow functions preferred
// Use destructuring
// 2-space indentation

const UserCard = ({ user, onDelete }) => {
  const handleClick = () => {
    onDelete(user.id);
  };

  return (
    <div className="user-card">
      <h3>{user.name}</h3>
    </div>
  );
};

export default UserCard;
```

Check with ESLint:
```bash
npm run lint
```

### Commit Messages

Follow conventional commits:

```
type(scope): subject

body (optional)

footer (optional)
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Adding tests
- `chore`: Build, dependencies, etc.

Examples:
```
feat(monitoring): Add support for POST requests
fix(auth): Correct JWT expiration validation
docs(readme): Update deployment instructions
refactor(notifications): Extract adapter pattern
test(apis): Add test for CRUD operations
```

## Documentation

### When to Update Docs

- New features: Add to [ARCHITECTURE.md](./ARCHITECTURE.md)
- API changes: Update [docs/API_ENDPOINTS.md](./docs/API_ENDPOINTS.md)
- Setup changes: Update [SETUP.md](./SETUP.md)
- Deployment changes: Update [DEPLOYMENT.md](./DEPLOYMENT.md)
- Future features: Add to [ROADMAP.md](./ROADMAP.md)

### Documentation Standards

- Use clear, concise language
- Include examples where helpful
- Keep line length ≤ 80 characters
- Use Markdown formatting consistently
- Add code syntax highlighting

## Testing

### Backend Tests

```python
# tests/test_auth.py
import pytest
from app.services.auth import AuthService

def test_register_user():
    user = AuthService.register("testuser", "test@example.com", "password123")
    assert user.username == "testuser"
    assert user.email == "test@example.com"

def test_invalid_email():
    with pytest.raises(ValueError):
        AuthService.register("user", "invalid-email", "password123")
```

Run tests:
```bash
pytest tests/ -v
pytest tests/test_auth.py::test_register_user  # Specific test
```

### Frontend Tests

```javascript
// src/components/__tests__/Button.test.jsx
import { render, screen } from '@testing-library/react';
import Button from '../Button';

test('renders button with text', () => {
  render(<Button>Click me</Button>);
  expect(screen.getByText('Click me')).toBeInTheDocument();
});
```

Run tests:
```bash
npm test
```

### Test Coverage

Aim for:
- Backend: 80%+ coverage
- Frontend: 70%+ coverage

Check coverage:
```bash
pytest --cov=app
```

## Reporting Issues

### Bug Reports

Include:
- Description of the bug
- Steps to reproduce
- Expected behavior
- Actual behavior
- Environment (OS, Python/Node version, etc.)
- Error logs if applicable

Template:
```markdown
## Bug Description
[Describe the bug]

## Steps to Reproduce
1. [First step]
2. [Second step]

## Expected Behavior
[What should happen]

## Actual Behavior
[What actually happens]

## Environment
- OS: [e.g., macOS]
- Python: [e.g., 3.11.0]
- Node: [e.g., 20.10.0]

## Logs
[Include error logs if applicable]
```

### Feature Requests

Include:
- Description of the feature
- Use case / motivation
- Proposed implementation (optional)
- Examples or mockups (optional)

Template:
```markdown
## Feature Description
[Describe the feature]

## Use Case
[Why is this needed?]

## Proposed Implementation
[Optional: How would you implement this?]

## Additional Context
[Any other context]
```

## Pull Request Process

1. **Before Creating PR**
   - [ ] Tests pass locally
   - [ ] Code is formatted correctly
   - [ ] No linting errors
   - [ ] Documentation is updated
   - [ ] Commits are well-organized

2. **PR Description**
   - [ ] Clear title
   - [ ] Detailed description
   - [ ] Related issues linked
   - [ ] Testing instructions provided

3. **Review Process**
   - [ ] Address reviewer feedback promptly
   - [ ] Re-request review after changes
   - [ ] Be open to suggestions

4. **Merging**
   - [ ] All checks pass
   - [ ] At least 1 approval
   - [ ] Commits are clean

## Development Tips

### Useful Commands

```bash
# Backend
cd backend
source .venv/bin/activate
python -m uvicorn app.main:app --reload

# Frontend
cd frontend
npm run dev

# Docker
docker-compose up -d
docker-compose logs -f backend

# Database
psql postgresql://postgres:postgres@localhost:5432/api_sentinel_dev
```

### Debugging

**Python:**
```python
import pdb; pdb.set_trace()  # Breakpoint
```

**JavaScript:**
```javascript
debugger;  // Breakpoint
console.log(variable);  // Logging
```

### Common Issues

**Port already in use:**
```bash
lsof -i :8000
kill -9 <PID>
```

**Database connection issues:**
```bash
psql postgresql://postgres:postgres@localhost:5432/postgres
```

**Clear Docker:**
```bash
docker-compose down -v
docker-compose up -d
```

## Recognition

Contributors will be:
- Listed in README.md
- Mentioned in release notes
- Added to CONTRIBUTORS.md file

## License

By contributing to API Sentinel, you agree that your contributions will be licensed under its MIT License.

## Getting Help

- Check existing [GitHub Issues](https://github.com/yourusername/api-sentinel/issues)
- Read [documentation](./README.md)
- Join community discussions
- Reach out to maintainers

---

Thank you for contributing to API Sentinel! 🚀
