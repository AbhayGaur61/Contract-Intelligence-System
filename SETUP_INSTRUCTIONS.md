# Contract Intelligence System - Setup Instructions

## Quick Start (Recommended)

### Option 1: Automated Setup Script
```bash
# Make the script executable (if not already done)
chmod +x setup_and_run.sh

# Run the automated setup
./setup_and_run.sh setup

# Start all services
./setup_and_run.sh start

# Check status
./setup_and_run.sh status

# Run tests
./setup_and_run.sh test
```

### Option 2: Manual Setup

## Prerequisites Installation

### 1. Install Required Tools
```bash
# Install Python 3.11+
brew install python@3.11

# Install Node.js 18+
brew install node@18

# Install MongoDB
brew tap mongodb/brew
brew install mongodb-community

# Install Redis
brew install redis
```

### 2. Start Required Services
```bash
# Start MongoDB
brew services start mongodb/brew/mongodb-community

# Start Redis
brew services start redis

# Verify services are running
brew services list
```

## Backend Setup

### 1. Setup Python Environment
```bash
cd backend

# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Set Environment Variables
```bash
export MONGO_URI=mongodb://localhost:27017
export MONGO_DB_NAME=contracts_db
export MONGO_COLLECTION=contracts
export REDIS_URL=redis://localhost:6379/0
```

### 3. Start Backend API
```bash
# In backend directory with venv activated
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Worker Setup

### 1. Setup Worker Environment
```bash
cd worker

# Use the same virtual environment as backend
source ../backend/venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Start Celery Worker
```bash
# In worker directory with venv activated
celery -A tasks.celery_app worker --loglevel=info -Q contracts
```

## Frontend Setup

### 1. Install Dependencies
```bash
cd frontend

# Install Node.js dependencies
npm install
```

### 2. Start Frontend
```bash
# In frontend directory
npm run dev
```

## Verification Steps

### 1. Check Service Status
```bash
# Backend health check
curl http://localhost:8000/

# Frontend check
curl http://localhost:3000/

# MongoDB connection
mongosh contracts_db --eval "db.runCommand('ping')"

# Redis connection
redis-cli ping
```

### 2. Test API Endpoints
```bash
# Upload a contract
curl -X POST "http://localhost:8000/api/v1/contracts/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample_contract.pdf"

# Check processing status
curl "http://localhost:8000/api/v1/contracts/{contract_id}/status"

# Get parsed results
curl "http://localhost:8000/api/v1/contracts/{contract_id}"

# List all contracts
curl "http://localhost:8000/api/v1/contracts"

# Get statistics
curl "http://localhost:8000/api/v1/contracts/stats/summary"
```

### 3. Run Automated Tests
```bash
# Run the test script
python3 test_system.py
```

## Access Points

- **Frontend Application**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **MongoDB**: localhost:27017
- **Redis**: localhost:6379

## Troubleshooting

### Common Issues

1. **MongoDB Connection Failed**
   - Check if MongoDB service is running: `brew services list`
   - Start MongoDB: `brew services start mongodb/brew/mongodb-community`

2. **Redis Connection Failed**
   - Check if Redis service is running: `brew services list`
   - Start Redis: `brew services start redis`

3. **Python Dependencies Issues**
   - Ensure you're using Python 3.11+: `python3.11 --version`
   - Recreate virtual environment: `rm -rf venv && python3.11 -m venv venv`

4. **Node.js Dependencies Issues**
   - Clear npm cache: `npm cache clean --force`
   - Delete node_modules: `rm -rf node_modules && npm install`

5. **Port Already in Use**
   - Check what's using the port: `lsof -i :8000` or `lsof -i :3000`
   - Kill the process or use different ports

### Service Management

```bash
# Stop all services
./setup_and_run.sh stop

# View logs
./setup_and_run.sh logs

# Clean up
./setup_and_run.sh cleanup

# Check status
./setup_and_run.sh status
```

## Development Workflow

1. **Start services**: `./setup_and_run.sh start`
2. **Make code changes** in respective directories
3. **Services auto-reload** (backend with uvicorn --reload, frontend with Vite)
4. **Test changes** using the test script or manual API calls
5. **View logs**: `./setup_and_run.sh logs`
6. **Stop services**: `./setup_and_run.sh stop`

## File Structure

```
TechAssignment-main/
├── backend/                 # FastAPI backend
│   ├── app/                # Application code
│   ├── requirements.txt    # Python dependencies
│   └── venv/              # Virtual environment
├── worker/                 # Celery worker
│   ├── tasks.py           # Background tasks
│   └── requirements.txt   # Worker dependencies
├── frontend/               # React frontend
│   ├── src/               # Source code
│   ├── package.json       # Node.js dependencies
│   └── node_modules/      # Installed packages
├── setup_and_run.sh       # Automated setup script
├── test_system.py         # System test script
└── sample_contract.pdf    # Sample contract for testing
```

## Next Steps

After successful setup:

1. **Explore the Frontend**: Visit http://localhost:3000
2. **Upload Contracts**: Use the drag-and-drop interface
3. **Monitor Processing**: Watch the real-time status updates
4. **View Results**: Check parsed data and confidence scores
5. **API Development**: Use http://localhost:8000/docs for API exploration

## Support

If you encounter issues:

1. Check the troubleshooting section above
2. Review service logs: `./setup_and_run.sh logs`
3. Verify all prerequisites are installed
4. Ensure all services are running
5. Check the main README.md for additional information
