# CI/CD and Test Automation Setup for Itinerizer

## 🚀 Overview

This document describes the comprehensive CI/CD and test automation infrastructure set up for the Itinerizer project. The setup includes automated testing, code quality checks, security scanning, performance monitoring, and deployment automation.

## 📁 Setup Files Created

### GitHub Actions Workflows
- `.github/workflows/ci.yml` - Main CI/CD pipeline
- `.github/workflows/scheduled.yml` - Scheduled tests and maintenance

### Docker Configuration
- `docker/Dockerfile` - Production container
- `docker/Dockerfile.test` - Test environment container  
- `docker/Dockerfile.dev` - Development environment container
- `docker-compose.yml` - Production services orchestration
- `docker-compose.test.yml` - Test environment orchestration

### Development Tools
- `.pre-commit-config.yaml` - Pre-commit hooks configuration
- `Makefile` - Common development tasks automation
- `setup-hooks.sh` - Development environment setup script
- `.pylintrc` - Python linting configuration
- `.dockerignore` - Docker build exclusions

### Test Automation Scripts
- `scripts/test-automation.sh` - Advanced test automation
- `scripts/coverage-tracker.py` - Coverage tracking and analysis
- `validate-ci.sh` - CI/CD pipeline validation

## 🔧 Quick Start

### 1. Initial Setup
```bash
# Install development dependencies and set up hooks
make setup

# Or manually run the setup script
./setup-hooks.sh
```

### 2. Run Tests
```bash
# Run all tests
make test

# Run specific test types
make test-unit
make test-e2e
make test-smoke

# Run tests in parallel
make test-parallel
```

### 3. Code Quality Checks
```bash
# Run all quality checks
make lint

# Format code
make format

# Security scan
make security

# Generate coverage report
make coverage
```

### 4. Docker Testing
```bash
# Build and test in Docker
make docker-test

# Run full Docker test suite
docker-compose -f docker-compose.test.yml up --build
```

## 🏗️ CI/CD Pipeline Features

### Main CI Pipeline (`.github/workflows/ci.yml`)

#### Jobs:
1. **Code Quality & Linting**
   - Black code formatting check
   - Flake8 linting
   - MyPy type checking
   - Bandit security scanning
   - Safety dependency vulnerability check

2. **Unit Tests** (Matrix: Python 3.9-3.12)
   - Pytest execution with coverage
   - XML and HTML coverage reports
   - Codecov integration

3. **End-to-End Tests**
   - Full application testing
   - API server integration
   - Coverage reporting

4. **Integration Tests**
   - Web UI testing
   - Cross-service communication
   - Screenshot capture

5. **Performance Tests**
   - Benchmark execution
   - Performance regression detection
   - Load testing with Locust

6. **Coverage Report**
   - Combined coverage analysis
   - Coverage badge generation
   - Threshold validation (80% default)

7. **Security Scan**
   - Trivy vulnerability scanning
   - CodeQL analysis
   - SARIF reporting

8. **Docker Build & Test**
   - Container image building
   - Docker-based testing
   - Multi-stage validation

9. **Deploy to Staging** (main branch)
   - Automated deployment
   - Smoke test execution
   - Environment validation

### Scheduled Pipeline (`.github/workflows/scheduled.yml`)

#### Jobs:
1. **Nightly Tests** (Daily 2 AM UTC)
   - Full test suite execution
   - Extended coverage analysis
   - Detailed reporting

2. **Security Audit** (Weekly Monday 6 AM UTC)
   - pip-audit dependency scanning
   - Safety vulnerability check
   - Bandit security analysis
   - Semgrep code scanning

3. **Performance Benchmark**
   - Load testing
   - Performance metrics
   - Regression detection

4. **Dependency Audit**
   - Outdated package detection
   - Dependency tree analysis
   - Vulnerability assessment

## 🐳 Docker Environments

### Development Environment
```bash
# Start development container
docker-compose up dev

# Access development shell
docker-compose exec dev bash
```

### Test Environment
```bash
# Run all tests in Docker
docker-compose -f docker-compose.test.yml up

# Run specific test suites
docker-compose -f docker-compose.test.yml up unit-tests
docker-compose -f docker-compose.test.yml up e2e-tests
```

### Production Environment
```bash
# Start production services
docker-compose up app

# Scale services
docker-compose up --scale app=3
```

## 🔍 Advanced Test Automation

### Test Automation Script (`scripts/test-automation.sh`)

Features:
- Custom test suite selection
- Parallel execution
- Multiple output formats (JUnit, TAP, JSON, HTML)
- Performance profiling
- Memory leak detection
- Stress testing
- Watch mode for continuous testing
- Notification system (Slack, Discord)

Examples:
```bash
# Run custom test selection with reports
./scripts/test-automation.sh --suite custom --format html --reports

# Run stress tests with profiling
./scripts/test-automation.sh --stress-test --profile --timeout 600

# Watch mode for development
./scripts/test-automation.sh --watch --suite unit

# Docker mode with notifications
./scripts/test-automation.sh --docker --notify --slack-webhook $SLACK_URL
```

### Coverage Tracking (`scripts/coverage-tracker.py`)

Features:
- Historical coverage tracking
- Trend analysis
- Coverage badge generation
- Detailed reporting (HTML, JSON, text)
- Database storage
- Git integration

Examples:
```bash
# Track current coverage
./scripts/coverage-tracker.py --track

# Generate HTML report
./scripts/coverage-tracker.py --report html

# Check coverage threshold
./scripts/coverage-tracker.py --threshold 80

# Show coverage trends
./scripts/coverage-tracker.py --trends
```

## 🛡️ Pre-commit Hooks

Automatically runs on every commit:
- Code formatting (Black, isort)
- Linting (Flake8, MyPy)
- Security scanning (Bandit)
- Dependency vulnerability check (Safety)
- Custom project validations
- Test execution (on pre-push)

## 📊 Makefile Commands

### Testing
- `make test` - Run all tests
- `make test-unit` - Unit tests only
- `make test-e2e` - End-to-end tests
- `make coverage` - Generate coverage report

### Code Quality
- `make lint` - Run all linting
- `make format` - Format code
- `make security` - Security scans
- `make validate` - Full validation pipeline

### Development
- `make install` - Install dependencies
- `make setup` - Setup development environment
- `make clean` - Clean temporary files
- `make run-api` - Start API server
- `make run-web` - Start web UI

### Docker
- `make docker-build` - Build Docker images
- `make docker-test` - Test in Docker
- `make docker-clean` - Clean Docker artifacts

## 🔧 Configuration Files

### pytest.ini
- Test discovery patterns
- Coverage settings
- Markers for test organization
- Logging configuration

### .pre-commit-config.yaml
- Hook definitions
- Tool configurations
- Custom validations
- CI integration

### .pylintrc
- Python linting rules
- Code quality standards
- Project-specific settings

## 📈 Monitoring and Reporting

### Coverage Reports
- HTML reports in `htmlcov/`
- XML reports for CI integration
- Historical tracking in `.coverage_history.db`
- Badge generation for README

### Test Reports
- JUnit XML for CI systems
- HTML reports with screenshots
- JSON reports for automation
- Performance benchmarks

### Security Reports
- Bandit security analysis
- Safety vulnerability reports
- Dependency audit results
- SARIF format for GitHub integration

## 🚨 Notifications

### Supported Platforms
- Slack (webhook integration)
- Discord (webhook integration)
- GitHub notifications (built-in)

### Notification Events
- Test failures
- Coverage threshold violations
- Security vulnerabilities found
- Scheduled test results
- Deployment status

## 🎯 Best Practices

### Development Workflow
1. Create feature branch
2. Make changes
3. Pre-commit hooks validate changes
4. Push to trigger CI pipeline
5. Review CI results
6. Merge after all checks pass

### Testing Strategy
- Unit tests for individual components
- Integration tests for API endpoints
- End-to-end tests for complete workflows
- Performance tests for critical paths
- Security tests for vulnerability detection

### Code Quality
- 80% minimum code coverage
- Pre-commit hook validation
- Automated formatting
- Type checking
- Security scanning

## 📝 Customization

### Adding New Tests
1. Create test files in appropriate directory (`tests/unit/`, `tests/e2e/`)
2. Use pytest markers for organization
3. Update test configuration if needed

### Modifying CI Pipeline
1. Edit `.github/workflows/ci.yml`
2. Test changes locally with `act` (if available)
3. Use `validate-ci.sh` to check configuration

### Adding New Tools
1. Update requirements files
2. Add to pre-commit configuration
3. Update Makefile targets
4. Add to Docker configurations

## 🆘 Troubleshooting

### Common Issues
1. **Tests fail locally but pass in CI**: Check Python version and dependencies
2. **Pre-commit hooks fail**: Run `pre-commit clean` and reinstall
3. **Docker builds fail**: Check `.dockerignore` and build context
4. **Coverage below threshold**: Use coverage reports to identify missing tests

### Validation
Run `./validate-ci.sh` to check the complete setup and identify issues.

## 📚 Additional Resources

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Docker Documentation](https://docs.docker.com/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Pre-commit Documentation](https://pre-commit.com/)
- [Make Documentation](https://www.gnu.org/software/make/manual/)

---

**Note**: This CI/CD setup provides a production-ready testing and deployment pipeline. Customize the configuration files as needed for your specific requirements and infrastructure.