# Contributing to Upwork Autopilot AI Agent

First off, thank you for considering contributing to Upwork Autopilot AI Agent! It's people like you that make this tool better for everyone.

## 🎯 Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to the project maintainers.

## 🤔 How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check the existing issues to avoid duplicates. When you create a bug report, include as many details as possible:

**Bug Report Template:**
```markdown
**Describe the bug**
A clear and concise description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

**Expected behavior**
A clear and concise description of what you expected to happen.

**Screenshots**
If applicable, add screenshots to help explain your problem.

**Environment:**
 - OS: [e.g. Windows, macOS, Linux]
 - Python Version: [e.g. 3.11]
 - Version: [e.g. 1.0.0]

**Additional context**
Add any other context about the problem here.
```

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

**Enhancement Template:**
```markdown
**Is your feature request related to a problem?**
A clear and concise description of what the problem is.

**Describe the solution you'd like**
A clear and concise description of what you want to happen.

**Describe alternatives you've considered**
A clear and concise description of any alternative solutions or features you've considered.

**Additional context**
Add any other context or screenshots about the feature request here.
```

### Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Make your changes** following our coding standards
3. **Test your changes** thoroughly
4. **Update documentation** if needed
5. **Submit a pull request** with a clear description

## 💻 Development Setup

### Prerequisites
- Python 3.11 or higher
- Git
- Virtual environment tool (venv, virtualenv, or conda)

### Setup Steps

```bash
# 1. Fork and clone the repository
git clone https://github.com/YOUR_USERNAME/upwork-autopilot-ai-agent.git
cd upwork-autopilot-ai-agent

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install development dependencies
pip install pytest black flake8 mypy

# 5. Run tests
pytest tests/

# 6. Run demo to verify setup
python demo.py
```

## 📝 Coding Standards

### Python Style Guide

We follow PEP 8 with some modifications:

```python
# Good
def analyze_job_requirements(job_data: Dict) -> Dict:
    """
    Analyze job requirements and return structured analysis.
    
    Args:
        job_data: Dictionary containing job information
        
    Returns:
        Dictionary with analysis results
    """
    analysis = {
        'complexity': calculate_complexity(job_data),
        'requirements': extract_requirements(job_data)
    }
    return analysis

# Bad
def analyze(j):
    a = {}
    a['c'] = calc(j)
    return a
```

### Code Formatting

Use `black` for automatic formatting:

```bash
black *.py
```

### Type Hints

Always use type hints for function parameters and return values:

```python
from typing import Dict, List, Optional

def process_proposals(jobs: List[JobListing]) -> List[Proposal]:
    """Process jobs and generate proposals."""
    proposals = []
    for job in jobs:
        proposal = generate_proposal(job)
        proposals.append(proposal)
    return proposals
```

### Documentation

- **Docstrings**: Use Google-style docstrings for all functions and classes
- **Comments**: Explain "why" not "what" - code should be self-explanatory
- **README**: Update README.md for user-facing changes

Example docstring:
```python
def calculate_optimal_bid(self, job: JobListing, positioning: Dict) -> float:
    """
    Calculate optimal bid amount based on multiple factors.
    
    Args:
        job: JobListing object containing job details
        positioning: Dictionary with positioning strategy
        
    Returns:
        Optimal bid amount as float
        
    Raises:
        ValueError: If job budget is invalid
        
    Example:
        >>> bid = engine.calculate_optimal_bid(job, {'strategy': 'competitive'})
        >>> print(f"Suggested bid: ${bid}")
        Suggested bid: $450.0
    """
    # Implementation
```

## 🧪 Testing

### Writing Tests

Create tests in the `tests/` directory:

```python
# tests/test_proposal_engine.py
import pytest
from proposal_engine import ProposalEngine
from core_agent import UpworkAutopilotAgent

def test_proposal_generation():
    """Test basic proposal generation."""
    agent = UpworkAutopilotAgent()
    engine = ProposalEngine(agent)
    
    # Create test job
    test_job = create_test_job()
    
    # Generate proposal
    proposal = engine.generate_proposal(test_job)
    
    # Assertions
    assert proposal is not None
    assert proposal.word_count >= 120
    assert proposal.word_count <= 180
    assert proposal.suggested_bid > 0
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_proposal_engine.py

# Run with coverage
pytest --cov=. --cov-report=html
```

## 🔍 Code Review Process

### What We Look For

1. **Functionality**: Does it work as intended?
2. **Code Quality**: Is it clean, readable, and maintainable?
3. **Tests**: Are there adequate tests?
4. **Documentation**: Is it well-documented?
5. **Performance**: Is it efficient?
6. **Security**: Are there any security concerns?

### Review Checklist

- [ ] Code follows style guidelines
- [ ] All tests pass
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] No security vulnerabilities
- [ ] Performance impact considered
- [ ] Backward compatibility maintained

## 🌿 Branch Naming Convention

Use descriptive branch names:

- `feature/add-new-scanner` - New features
- `fix/proposal-generation-bug` - Bug fixes
- `docs/update-readme` - Documentation updates
- `refactor/optimize-job-scanner` - Code refactoring
- `test/add-unit-tests` - Test additions

## 📋 Commit Message Guidelines

Write clear, descriptive commit messages:

```
feat: Add dynamic pricing algorithm to proposal engine

- Implement market-based pricing calculation
- Add competition level adjustment
- Include client history weighting
- Update tests for new pricing logic

Closes #123
```

### Commit Message Format

```
<type>: <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

## 🚀 Release Process

### Version Numbering

We use [Semantic Versioning](https://semver.org/):
- MAJOR version for incompatible API changes
- MINOR version for new functionality (backward compatible)
- PATCH version for bug fixes (backward compatible)

Example: `v1.2.3`

### Creating a Release

1. Update version numbers
2. Update CHANGELOG.md
3. Create release branch
4. Tag the release
5. Create GitHub release with notes

## 🎨 Areas for Contribution

### High Priority
- [ ] Upwork API integration
- [ ] Advanced proposal A/B testing
- [ ] Machine learning for proposal optimization
- [ ] Real-time performance dashboard
- [ ] Mobile app integration

### Medium Priority
- [ ] Additional data providers
- [ ] Enhanced risk assessment
- [ ] Multi-language support
- [ ] Advanced analytics
- [ ] Email notification system

### Good First Issues
- [ ] Improve error messages
- [ ] Add more unit tests
- [ ] Update documentation
- [ ] Fix typos
- [ ] Add code comments

## 📞 Getting Help

- 💬 [GitHub Discussions](https://github.com/YOUR_USERNAME/upwork-autopilot-ai-agent/discussions)
- 🐛 [Issue Tracker](https://github.com/YOUR_USERNAME/upwork-autopilot-ai-agent/issues)
- 📧 Email: your-email@example.com

## 🙏 Recognition

Contributors will be recognized in:
- README.md Contributors section
- Release notes
- Project documentation

Thank you for contributing to Upwork Autopilot AI Agent! 🎉