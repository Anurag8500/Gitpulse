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

### Phase 1 — Foundation & GitHub Data Pipeline (Completed)

- [x] Project initialized
- [x] Python virtual environment configured
- [x] GitHub REST API client
- [x] Environment variable configuration
- [x] GitHub user profile & recent event data retrieval
- [x] Active repository extraction from events
- [x] Raw JSON data persistence with timestamped filenames
- [x] CLI reporting showing event types and active repositories

### Upcoming Phases (2 to 10)
- [ ] Phase 2 — Robust Data Collection & Testing
- [ ] Phase 3 — Pandas Data Pipeline & GraphQL Integration
- [ ] Phase 4 — Developer Analytics Engine
- [ ] Phase 5 — Machine Learning Engine
- [ ] Phase 6 — Scheduled Collection & Notifications
- [ ] Phase 7 — Backend API
- [ ] Phase 8 — AI Agent (GitPulse Agent)
- [ ] Phase 9 — Web Dashboard
- [ ] Phase 10 — Deployment, Polish & Developer Digital Twin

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
3. **Run the Phase 1 pipeline**:
   ```bash
   python src/main.py
   ```

## Example Console Output

Here is the console output from a successful data collection run:

![GitPulse Phase 0 Run Output](Screenshot%202026-08-25%20235556.png)