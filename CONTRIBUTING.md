# Contributing to Diagnostic Platform

First off, thank you for considering contributing to Diagnostic Platform! It's people like you that make this tool better for computer repair professionals worldwide.

## Code of Conduct

### Our Pledge
We are committed to providing a welcoming and inspiring community for all. Please be respectful and constructive in your interactions.

### Our Standards
- ✅ Using welcoming and inclusive language
- ✅ Being respectful of differing viewpoints
- ✅ Gracefully accepting constructive criticism
- ✅ Focusing on what is best for the community
- ✅ Showing empathy towards others

## How Can I Contribute?

### Reporting Bugs

**Before Submitting a Bug Report:**
- Check the documentation in the `Documentation/` folder
- Search existing issues to avoid duplicates
- Collect relevant information about your environment

**When Submitting a Bug Report, Include:**
- **Clear title** describing the issue
- **Steps to reproduce** the problem
- **Expected behavior** vs actual behavior
- **Screenshots** (if applicable)
- **Environment details:**
  - OS version (Windows 10/11, etc.)
  - Python version
  - Backend version
  - .NET version (if applicable)
- **Log files or error messages**

**Template:**
```markdown
## Bug Description
[Clear description of the bug]

## Steps to Reproduce
1. Step one
2. Step two
3. Step three

## Expected Behavior
[What should happen]

## Actual Behavior
[What actually happens]

## Environment
- OS: Windows 11 Pro
- Python: 3.11.2
- Backend: v1.0.0

## Additional Context
[Any other relevant information]
```

### Suggesting Enhancements

We love enhancement suggestions! Here's how to suggest one:

**Before Submitting:**
- Check if the enhancement is already planned in `CHANGELOG.md` (Unreleased section)
- Review the roadmap in `RELEASE_NOTES.md`
- Search existing suggestions

**When Suggesting an Enhancement:**
- **Use a clear, descriptive title**
- **Provide detailed explanation** of the suggested feature
- **Explain the use case** - why is this valuable?
- **Describe alternatives** you've considered
- **Include mockups** (if UI-related)

### Adding Diagnostic Rules

One of the most valuable contributions is adding new diagnostic rules!

**Structure of a Diagnostic Rule:**
```json
{
    "id": "CATEGORY_001",
    "name": "Rule Name",
    "category": "Category Name",
    "severity": "Critical|High|Medium|Low",
    "description": "What this rule checks",
    "condition": {
        "type": "and|or",
        "rules": [
            {
                "field": "metric_name",
                "operator": "gt|lt|eq|contains",
                "value": "threshold"
            }
        ]
    },
    "recommendation": "What to do to fix this issue",
    "evidence_required": ["metric1", "metric2"]
}
```

**Steps to Add a Rule:**
1. Create rule JSON in appropriate category file in `rules/`
2. Add tests in `TEST/DIAG APP/test_diagnostic_engine.py`
3. Run validation: `python TEST/DIAG APP/validate_rules.py`
4. Update `Documentation/DIAGNOSTIC_RULES_REFERENCE.md`
5. Submit pull request with rule description

**Rule Quality Standards:**
- ✅ Must have unique ID
- ✅ Clear, actionable description
- ✅ Appropriate severity level
- ✅ Evidence-based condition
- ✅ Specific, helpful recommendation
- ✅ Tested with real-world data

### Improving Documentation

Documentation improvements are always welcome!

**Types of Documentation Contributions:**
- Fixing typos and grammar
- Adding examples and tutorials
- Improving clarity of existing docs
- Translating documentation
- Creating video tutorials
- Writing blog posts or case studies

**Documentation Standards:**
- Use clear, concise language
- Include code examples where relevant
- Add screenshots for UI-related docs
- Follow existing formatting style
- Update table of contents if adding sections

### Contributing Code

**Development Setup:**

1. **Fork and clone the repository**
   ```bash
   git clone https://github.com/yourusername/DiagnosticPlatform.git
   cd DiagnosticPlatform
   ```

2. **Set up development environment**
   ```bash
   python setup.py
   ```

3. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

4. **Make your changes**
   - Follow coding standards below
   - Write tests for new functionality
   - Update documentation as needed

5. **Run tests**
   ```bash
   python TEST/DIAG APP/test_comprehensive.py
   ```

6. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add: Brief description of changes"
   ```

7. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

8. **Submit a Pull Request**
   - Use clear, descriptive title
   - Reference any related issues
   - Describe what changed and why
   - Include test results

## Coding Standards

### Python Code (Backend)

**Style Guide:**
- Follow PEP 8 style guide
- Use meaningful variable names
- Add docstrings to all functions and classes
- Keep functions focused and small
- Use type hints where possible

**Example:**
```python
def calculate_cpu_score(usage: float, temperature: float) -> dict:
    """
    Calculate CPU health score based on usage and temperature.
    
    Args:
        usage: CPU usage percentage (0-100)
        temperature: CPU temperature in Celsius
        
    Returns:
        dict: Score and health status
    """
    # Implementation
    pass
```

**Testing:**
- Write unit tests for all new functions
- Maintain test coverage above 80%
- Use descriptive test names
- Test edge cases and error conditions

### .NET Code (Client Applications - Future)

**Style Guide:**
- Follow Microsoft C# coding conventions
- Use async/await for I/O operations
- Implement proper error handling
- Use dependency injection
- Follow SOLID principles

### Commit Message Format

**Structure:**
```
Type: Brief description (50 chars or less)

More detailed explanation if needed (wrap at 72 chars).
- Bullet points for multiple changes
- Reference issue numbers

Fixes #123
```

**Types:**
- `Add:` New features or functionality
- `Fix:` Bug fixes
- `Update:` Updates to existing features
- `Remove:` Removing features or code
- `Docs:` Documentation changes
- `Test:` Adding or updating tests
- `Refactor:` Code refactoring
- `Style:` Formatting changes
- `Build:` Build system changes

**Examples:**
```
Add: CPU temperature diagnostic rule

Implements new rule to detect CPU overheating based on sensor data.
Includes tests and documentation updates.

Fixes #45
```

```
Fix: Backend authentication token expiration

Token was expiring too quickly. Updated to 30 minutes and added
refresh token capability.

Fixes #67
```

## Pull Request Process

1. **Ensure all tests pass** before submitting
2. **Update documentation** if you changed functionality
3. **Update CHANGELOG.md** with your changes
4. **Ensure code follows style guidelines**
5. **Get at least one code review** approval
6. **Squash commits** if requested
7. **Pull request will be merged** once approved

## Testing Requirements

### For All Contributions

**Must pass:**
- All existing tests continue to pass
- New code has corresponding tests
- Test coverage doesn't decrease
- Manual testing completed

**Run before submitting:**
```bash
# Quick smoke test
python TEST/DIAG APP/test_quick.py

# Full test suite
python TEST/DIAG APP/test_comprehensive.py

# Validate rules (if changed)
python TEST/DIAG APP/validate_rules.py
```

### For New Features

**Additional requirements:**
- Integration tests for user-facing features
- Edge case testing
- Performance testing (if applicable)
- Security testing (if security-related)

## Recognition

Contributors will be recognized in:
- CHANGELOG.md (with GitHub username)
- CONTRIBUTORS.md file (to be created)
- Release notes for significant contributions
- Special mentions in documentation

## Questions?

- **Technical questions:** Open an issue with "Question:" prefix
- **General inquiries:** [your-email@example.com]
- **Security issues:** Report privately to [security-email@example.com]

## License

By contributing, you agree that your contributions will be licensed under the same license as the project (see LICENSE file).

## Thank You!

Your contributions make Diagnostic Platform better for everyone. Whether you're fixing a typo, adding a feature, or helping with documentation, every contribution matters!

---

**Happy Contributing! 🎉**
