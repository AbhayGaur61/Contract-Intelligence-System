#!/bin/bash

# Contract Intelligence System - Setup and Run Script
# This script sets up and runs the complete system

set -e

echo "🚀 Contract Intelligence System - Setup and Run Script"
echo "======================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

# Check if required tools are installed
check_prerequisites() {
    print_step "Checking prerequisites..."
    
    # Check Python
    if command -v python3.11 &> /dev/null; then
        print_status "Python 3.11+ found: $(python3.11 --version)"
    else
        print_error "Python 3.11+ not found. Please install it first."
        print_warning "You can install it with: brew install python@3.11"
        exit 1
    fi
    
    # Check Node.js
    if command -v node &> /dev/null; then
        print_status "Node.js found: $(node --version)"
    else
        print_error "Node.js not found. Please install it first."
        print_warning "You can install it with: brew install node@18"
        exit 1
    fi
    
    # Check npm
    if command -v npm &> /dev/null; then
        print_status "npm found: $(npm --version)"
    else
        print_error "npm not found. Please install it first."
        exit 1
    fi
    
    # Check if MongoDB is running
    if pgrep -x "mongod" > /dev/null; then
        print_status "MongoDB is running"
    else
        print_warning "MongoDB is not running. Starting it..."
        brew services start mongodb/brew/mongodb-community
        sleep 5
    fi
    
    # Check if Redis is running
    if pgrep -x "redis-server" > /dev/null; then
        print_status "Redis is running"
    else
        print_warning "Redis is not running. Starting it..."
        brew services start redis
        sleep 3
    fi
}

# Setup backend
setup_backend() {
    print_step "Setting up backend..."
    
    cd backend
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        print_status "Creating Python virtual environment..."
        python3.11 -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    print_status "Installing Python dependencies..."
    pip install -r requirements.txt
    
    # Set environment variables
    export MONGO_URI=mongodb://localhost:27017
    export MONGO_DB_NAME=contracts_db
    export MONGO_COLLECTION=contracts
    export REDIS_URL=redis://localhost:6379/0
    
    print_status "Backend setup completed"
    cd ..
}

# Setup worker
setup_worker() {
    print_step "Setting up worker..."
    
    cd worker
    
    # Use the same virtual environment as backend
    source ../backend/venv/bin/activate
    
    # Install dependencies
    print_status "Installing worker dependencies..."
    pip install -r requirements.txt
    
    print_status "Worker setup completed"
    cd ..
}

# Setup frontend
setup_frontend() {
    print_step "Setting up frontend..."
    
    cd frontend
    
    # Install dependencies
    print_status "Installing Node.js dependencies..."
    npm install
    
    print_status "Frontend setup completed"
    cd ..
}

# Start services
start_services() {
    print_step "Starting services..."
    
    # Start backend in background
    print_status "Starting backend API..."
    cd backend
    source venv/bin/activate
    export MONGO_URI=mongodb://localhost:27017
    export MONGO_DB_NAME=contracts_db
    export MONGO_COLLECTION=contracts
    export REDIS_URL=redis://localhost:6379/0
    
    nohup uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > ../backend.log 2>&1 &
    BACKEND_PID=$!
    echo $BACKEND_PID > ../backend.pid
    cd ..
    
    # Wait for backend to start
    print_status "Waiting for backend to start..."
    sleep 10
    
    # Start worker in background
    print_status "Starting Celery worker..."
    cd worker
    source ../backend/venv/bin/activate
    export MONGO_URI=mongodb://localhost:27017
    export MONGO_DB_NAME=contracts_db
    export MONGO_COLLECTION=contracts
    export REDIS_URL=redis://localhost:6379/0
    
    nohup celery -A tasks.celery_app worker --loglevel=info -Q contracts > ../worker.log 2>&1 &
    WORKER_PID=$!
    echo $WORKER_PID > ../worker.pid
    cd ..
    
    # Wait for worker to start
    print_status "Waiting for worker to start..."
    sleep 5
    
    # Start frontend in background
    print_status "Starting frontend..."
    cd frontend
    nohup npm run dev > ../frontend.log 2>&1 &
    FRONTEND_PID=$!
    echo $FRONTEND_PID > ../frontend.pid
    cd ..
    
    print_status "All services started"
}

# Check service status
check_services() {
    print_step "Checking service status..."
    
    # Check backend
    if curl -s http://localhost:8000/ > /dev/null; then
        print_status "✅ Backend API is running at http://localhost:8000"
    else
        print_error "❌ Backend API is not responding"
    fi
    
    # Check frontend
    if curl -s http://localhost:3000/ > /dev/null; then
        print_status "✅ Frontend is running at http://localhost:3000"
    else
        print_error "❌ Frontend is not responding"
    fi
    
    # Check MongoDB
    if mongosh --eval "db.runCommand('ping')" > /dev/null 2>&1; then
        print_status "✅ MongoDB is running"
    else
        print_error "❌ MongoDB is not responding"
    fi
    
    # Check Redis
    if redis-cli ping > /dev/null 2>&1; then
        print_status "✅ Redis is running"
    else
        print_error "❌ Redis is not responding"
    fi
}

# Run tests
run_tests() {
    print_step "Running system tests..."
    
    if [ -f "test_system.py" ]; then
        print_status "Running automated tests..."
        python3 test_system.py
    else
        print_warning "Test script not found. Skipping automated tests."
    fi
}

# Show logs
show_logs() {
    print_step "Service logs (press Ctrl+C to exit)..."
    echo "Backend log:"
    tail -f backend.log &
    BACKEND_TAIL_PID=$!
    
    echo "Worker log:"
    tail -f worker.log &
    WORKER_TAIL_PID=$!
    
    echo "Frontend log:"
    tail -f frontend.log &
    FRONTEND_TAIL_PID=$!
    
    # Wait for user to stop
    trap "kill $BACKEND_TAIL_PID $WORKER_TAIL_PID $FRONTEND_TAIL_PID 2>/dev/null; exit" INT
    wait
}

# Stop services
stop_services() {
    print_step "Stopping services..."
    
    # Stop backend
    if [ -f "backend.pid" ]; then
        BACKEND_PID=$(cat backend.pid)
        if kill -0 $BACKEND_PID 2>/dev/null; then
            kill $BACKEND_PID
            print_status "Backend stopped"
        fi
        rm -f backend.pid
    fi
    
    # Stop worker
    if [ -f "worker.pid" ]; then
        WORKER_PID=$(cat worker.pid)
        if kill -0 $WORKER_PID 2>/dev/null; then
            kill $WORKER_PID
            print_status "Worker stopped"
        fi
        rm -f worker.pid
    fi
    
    # Stop frontend
    if [ -f "frontend.pid" ]; then
        FRONTEND_PID=$(cat frontend.pid)
        if kill -0 $FRONTEND_PID 2>/dev/null; then
            kill $FRONTEND_PID
            print_status "Frontend stopped"
        fi
        rm -f frontend.pid
    fi
    
    # Stop log tails
    pkill -f "tail -f" 2>/dev/null || true
    
    print_status "All services stopped"
}

# Cleanup
cleanup() {
    print_step "Cleaning up..."
    
    # Remove PID files
    rm -f backend.pid worker.pid frontend.pid
    
    # Remove log files
    rm -f backend.log worker.log frontend.log
    
    print_status "Cleanup completed"
}

# Main menu
show_menu() {
    echo ""
    echo "📋 Available commands:"
    echo "1. setup    - Setup the system (first time only)"
    echo "2. start    - Start all services"
    echo "3. status   - Check service status"
    echo "4. test     - Run system tests"
    echo "5. logs     - Show service logs"
    echo "6. stop     - Stop all services"
    echo "7. cleanup  - Clean up temporary files"
    echo "8. help     - Show this menu"
    echo "9. exit     - Exit the script"
    echo ""
}

# Main function
main() {
    case "${1:-help}" in
        "setup")
            check_prerequisites
            setup_backend
            setup_worker
            setup_frontend
            print_status "Setup completed successfully!"
            ;;
        "start")
            start_services
            check_services
            print_status "All services started successfully!"
            ;;
        "status")
            check_services
            ;;
        "test")
            run_tests
            ;;
        "logs")
            show_logs
            ;;
        "stop")
            stop_services
            ;;
        "cleanup")
            cleanup
            ;;
        "help")
            show_menu
            ;;
        "exit")
            print_status "Goodbye!"
            exit 0
            ;;
        *)
            print_error "Unknown command: $1"
            show_menu
            exit 1
            ;;
    esac
}

# Handle script arguments
if [ $# -eq 0 ]; then
    show_menu
    echo "Enter a command:"
    read -r command
    main "$command"
else
    main "$@"
fi
