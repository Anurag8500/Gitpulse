# GitPulse

> Personal Developer Intelligence System

GitPulse is a Python-based developer intelligence project that analyzes GitHub activity to understand coding behavior, productivity patterns, project health, and eventually predict developer activity using machine learning and AI agents.

## Vision

GitPulse aims to answer questions such as:

- When am I most productive?
- Which projects am I actively maintaining?
- Which projects are being neglected?
- How consistent am I as a developer?
- What type of work do I spend most of my time doing?
- Can machine learning predict my coding activity?
- What should I work on next?

## Current Status

### Phase 0 — GitHub Data Pipeline

- [x] Project initialized
- [x] Python virtual environment configured
- [x] GitHub API client
- [x] Environment variable configuration
- [x] GitHub user data retrieval
- [x] GitHub activity retrieval
- [x] Raw JSON data persistence
- [x] Basic event analysis
- [ ] Advanced analytics
- [ ] Pandas data pipeline
- [ ] Visualization
- [ ] Machine learning
- [ ] Developer behavior modeling
- [ ] AI agent
- [ ] Backend API
- [ ] Web dashboard

## Architecture

```text
GitHub
   ↓
GitHub REST API
   ↓
Python Data Collection
   ↓
Raw JSON
   ↓
Data Analysis
   ↓
Developer Intelligence
   ↓
Machine Learning
   ↓
AI Agent
```

## Getting Started

1. **Activate your virtual environment** and install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. **Configure your environment variables**:
   Create a `.env` file in the root of the project and add the following variables:
   ```env
   GITHUB_USERNAME=your_github_username
   GITHUB_TOKEN=your_github_personal_access_token
   ```
3. **Run the Phase 0 pipeline**:
   ```bash
   python src/main.py
   ```

## Example Console Output

Here is the console output from a successful data collection run:

![GitPulse Phase 0 Run Output](Screenshot%202026-08-25%20235556.png)