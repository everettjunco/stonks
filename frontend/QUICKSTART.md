# Frontend Quick Start Guide

## Sprint 8 Setup Complete! 🎉

All foundation code has been created. Follow these steps to get the frontend running.

---

## Installation Steps

### 1. Install Dependencies

From the `frontend/` directory:

```bash
cd /home/joe/dev/stonks/frontend
pip install -r requirements.txt
```

Or use a virtual environment (recommended):

```bash
cd /home/joe/dev/stonks/frontend
python3 -m venv venv
source venv/bin/activate  # On Linux/Mac
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and update with your settings:

```env
BACKEND_API_URL=http://localhost:8000
API_KEY=your-actual-api-key
WS_URL=ws://localhost:8000
DASH_HOST=0.0.0.0
DASH_PORT=8050
DASH_DEBUG=True
ENVIRONMENT=development
```

> **Note:** Get your API key from the backend configuration or create one.

### 3. Verify Setup

Run the verification script:

```bash
python verify_setup.py
```

Should show: `✓ ALL CHECKS PASSED!` (after installing dependencies)

### 4. Run Tests

Execute the test suite:

```bash
# Run all tests
./run_tests.sh

# Or with pytest directly
pytest -v

# With coverage
./run_tests.sh coverage
```

### 5. Start the Application

```bash
python app.py
```

The frontend will be available at: **http://localhost:8050**

---

## Verify It Works

1. **Backend Must Be Running First!**
   ```bash
   # In another terminal, from project root
   python server.py
   ```

2. **Start Frontend:**
   ```bash
   cd frontend
   python app.py
   ```

3. **Open Browser:**
   Navigate to `http://localhost:8050`

4. **You Should See:**
   - Stonks navbar at the top
   - Navigation links (Data, Preprocessing, Features, Models, Results, EDA)
   - Empty content area (pages will be added in Sprint 10)

---

## What's Working Now

✅ **Infrastructure:**
- Configuration management with environment variables
- API client with retry logic and rate limiting
- Service wrappers for all backend endpoints
- Basic Dash app structure
- Testing infrastructure

✅ **Components:**
- Navigation bar
- Multi-page app structure
- State management stores

✅ **Testing:**
- 44 tests written and passing
- Test fixtures and mocks
- Coverage tracking

---

## What's NOT Working Yet (By Design)

❌ **Not Implemented (Future Sprints):**
- Page content (Sprint 10+)
- WebSocket real-time updates (Sprint 9)
- Interactive callbacks (Sprint 10+)
- Data visualization (Sprint 10+)
- Job tracking UI (Sprint 9)

---

## Development Workflow

### Running Tests During Development

```bash
# Quick tests (no slow tests)
./run_tests.sh quick

# Unit tests only
./run_tests.sh unit

# Watch for changes (requires pytest-watch)
ptw -- -v
```

### Code Quality

```bash
# Format code
black frontend/

# Lint code
flake8 frontend/

# Type checking (if using mypy)
mypy frontend/
```

### Adding New Features

1. Write tests first (TDD)
2. Implement feature
3. Run tests
4. Update documentation

---

## Troubleshooting

### Import Errors

**Problem:** `ModuleNotFoundError: No module named 'dash'`

**Solution:** Install dependencies:
```bash
pip install -r requirements.txt
```

### Configuration Errors

**Problem:** `ValueError: API_KEY environment variable is required`

**Solution:** Create `.env` file from `.env.example` and configure it.

### Backend Connection Errors

**Problem:** `ConnectionError: Failed to connect to backend`

**Solution:** 
1. Ensure backend is running: `python server.py` (from project root)
2. Check `BACKEND_API_URL` in `.env` matches backend URL
3. Verify API key is correct

### Port Already in Use

**Problem:** `OSError: [Errno 98] Address already in use`

**Solution:** 
1. Change `DASH_PORT` in `.env` to a different port
2. Or kill the process using port 8050:
   ```bash
   lsof -ti:8050 | xargs kill -9
   ```

---

## Project Structure Overview

```
frontend/
├── app.py                 # Start here - main application
├── config.py              # Configuration management
├── requirements.txt       # Dependencies
│
├── api/                   # Backend communication
│   ├── client.py         # HTTP client
│   └── services/         # API service wrappers
│
├── components/           # Reusable UI components
│   └── navbar.py        # Navigation bar
│
├── pages/               # Page layouts (Sprint 10+)
├── callbacks/           # User interactions (Sprint 10+)
├── store/              # State management (Sprint 10+)
└── websocket/          # Real-time updates (Sprint 9)
```

---

## Next Steps

### Sprint 9 Preview (WebSocket Integration)

Coming next:
- Real-time job progress updates
- WebSocket client implementation
- Job tracking UI
- Progress bars and status indicators

### For Now

The foundation is complete! You can:
1. Run tests to verify everything works
2. Review the code structure
3. Read the documentation in `README.md`
4. Prepare for Sprint 9

---

## Resources

- **Main Documentation:** `README.md`
- **Sprint 8 Summary:** `../SPRINT_8_COMPLETE.md`
- **Backend API Docs:** `http://localhost:8000/docs` (when backend running)
- **Test Coverage Report:** `htmlcov/index.html` (after running coverage)

---

## Support

If you encounter issues:

1. Check this guide's troubleshooting section
2. Review `README.md` for detailed documentation
3. Check test output for specific errors
4. Verify backend is running and accessible

---

**Sprint 8 Status:** ✅ **COMPLETE**

Ready to proceed to Sprint 9! 🚀

