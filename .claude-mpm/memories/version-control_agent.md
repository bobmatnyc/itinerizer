# Version-Control Agent Memory - itinerizer

<!-- MEMORY LIMITS: 8KB max | 10 sections max | 15 items per section -->
<!-- Last Updated: 2025-08-14 01:26:46 | Auto-updated by: version-control -->

## Project Context
itinerizer: python (with c_cpp, javascript) standard application
- Main modules: itinerizer, itinerizer/server, itinerizer/__pycache__, itinerizer.egg-info
- Uses: fastapi, express, flask
- Testing: Python unittest pattern
- Key patterns: Object Oriented, Unit Testing

## Project Architecture
- Standard Application with python implementation
- Main directories: src, tests, docs
- Core modules: itinerizer, itinerizer/server, itinerizer/__pycache__, itinerizer.egg-info

## Coding Patterns Learned
- Python project: use type hints, follow PEP 8 conventions
- Project uses: Object Oriented
- Project uses: Unit Testing

## Implementation Guidelines
- Use pip for dependency management
- Follow python unittest pattern
- Follow pytest fixtures
- Key config files: requirements.txt, pyproject.toml, setup.py

## Domain-Specific Knowledge
<!-- Agent-specific knowledge for itinerizer domain -->
- Key project terms: server, pycache, info, itinerizer

## Effective Strategies
<!-- Successful approaches discovered through experience -->

## Common Mistakes to Avoid
- Avoid circular imports - use late imports when needed
- Don't ignore virtual environment - always activate before work
- Don't ignore database transactions in multi-step operations
- Avoid N+1 queries - use proper joins or prefetching

## Integration Points
- Sqlite database integration

## Performance Considerations
- Use list comprehensions over loops where appropriate
- Consider caching for expensive operations
- Index frequently queried columns
- Use connection pooling for database connections

## Current Technical Context
- Tech stack: python, fastapi, express
- Data storage: sqlite
- Key dependencies: pydantic, python-dateutil, pydantic>=2.0.0, python-dateutil>=2.8.2
- Documentation: README.md, CONTRIBUTING.md, CHANGELOG.md

## Recent Learnings
<!-- Most recent discoveries and insights -->
