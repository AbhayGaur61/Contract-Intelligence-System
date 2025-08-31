# **Contract Intelligence Parser - Technical Assignment**

## **Problem Statement**

You are tasked with building a contract intelligence system for an accounts receivable SaaS platform. The system needs to automatically process contracts, extract critical financial and operational data.

## **Business Context**

Modern businesses handle hundreds of contracts with varying formats, terms, and structures. Manual contract review is time-consuming and error-prone, leading to missed revenue opportunities, payment delays, and compliance issues. Your solution should automate contract analysis while providing confidence scores and gap identification for business users.

## **Technical Requirements**

### **Core System Architecture**
- **Backend**: Python-based REST API (FastAPI)
- **Database**: MongoDB
- **Frontend**: React web application
- **Deployment**: Fully dockerized solution
- **Processing**: Asynchronous contract parsing with status tracking

### **API Endpoints**

**1. Contract Upload** (POST `/contracts/upload`)
- Accept PDF contract files (up to 50MB)
- Return immediate response with `contract_id`
- Initiate background processing
- Non-blocking operation

**2. Processing Status** (GET `/contracts/{contract_id}/status`)
- Check parsing progress using contract ID
- Return processing state: `pending`, `processing`, `completed`, `failed`
- Include progress percentage and error details if applicable

**3. Contract Data** (GET `/contracts/{contract_id}`)
- Return parsed contract data in JSON format
- Include extracted fields and confidence scores
- Available only when processing is complete

**4. Contract List** (GET `/contracts`)
- Return paginated list of all contracts
- Include filtering capabilities (by status, date, score, etc.)
- Support sorting and search functionality

**5. Contract Download** (GET `/contracts/{contract_id}/download`)
- Download original contract file
- Maintain file integrity and proper headers

**6. Contract Statistics** (GET `/contracts/stats/summary`)
- Get overall contract processing statistics
- Include average scores and status breakdown

**7. Delete Contract** (DELETE `/contracts/{contract_id}`)
- Remove contract and associated files
- Clean up database records

### **Data Extraction Requirements**

Extract and structure the following information:

**1. Party Identification**
- Contract parties (customer, vendor, third parties)
- Legal entity names and registration details
- Authorized signatories and roles

**2. Account Information**
- Customer billing details
- Account numbers and references
- Contact information for billing/technical support

**3. Financial Details**
- Line items with descriptions, quantities, and unit prices
- Total contract value and currency
- Tax information and additional fees

**4. Payment Structure**
- Payment terms (Net 30, Net 60, etc.)
- Payment schedules and due dates
- Payment methods and banking details

**5. Revenue Classification**
- Identify recurring vs. one-time payments or both
- Subscription models and billing cycles
- Renewal terms and auto-renewal clauses

**6. Service Level Agreements**
- Performance metrics and benchmarks
- Penalty clauses and remedies
- Support and maintenance terms

### **Scoring Algorithm**

**Weighted Scoring System (0-100 points)**
- Financial completeness: 30 points
- Party identification: 25 points
- Payment terms clarity: 20 points
- SLA definition: 15 points
- Contact information: 10 points

**Gap Analysis**
- Explicitly identify missing critical fields
- Provide detailed breakdown by category
- Confidence scores for extracted data

### **Frontend Requirements**

**User Interface Features**
- Drag-and-drop contract upload
- Contract list with filtering, sorting, and search
- Detailed contract view with extracted data visualization
- Responsive design for desktop and mobile

**User Experience**
- Intuitive navigation and clean interface
- Clear indication of data confidence levels
- Real-time status updates
- Comprehensive data visualization

## **Features Implemented**

✅ **Complete Backend API** with all required endpoints
✅ **MongoDB Integration** for persistent storage
✅ **Comprehensive Contract Parser** using NLP and regex
✅ **Weighted Scoring System** as per requirements
✅ **Gap Analysis** with detailed breakdowns
✅ **Async Processing** with Celery workers
✅ **Modern React Frontend** with drag-and-drop
✅ **Contract Management** with filtering and search
✅ **Detailed Result Views** with confidence scores
✅ **Docker Configuration** for easy deployment
✅ **Error Handling** and validation
✅ **File Size Validation** (50MB limit)
✅ **PDF Format Validation**
✅ **Real-time Status Updates**

## **Quick Start**

### **Prerequisites**
- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### **1. Clone and Setup**
```bash
git clone <repository-url>
cd TechAssignment-main
```

### **2. Start with Docker (Recommended)**
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### **3. Access the Application**
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **MongoDB**: localhost:27017
- **Redis**: localhost:6379

### **4. Local Development Setup**

#### **Backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set environment variables
export MONGO_URI=mongodb://localhost:27017
export MONGO_DB_NAME=contracts_db
export MONGO_COLLECTION=contracts
export REDIS_URL=redis://localhost:6379/0

# Start the API
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### **Frontend**
```bash
cd frontend
npm install
npm run dev
```

#### **Worker**
```bash
cd worker
pip install -r requirements.txt
celery -A tasks.celery_app worker --loglevel=info -Q contracts
```

## **Usage Examples**

### **1. Upload a Contract**
```bash
curl -X POST "http://localhost:8000/api/v1/contracts/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample_contract.pdf"
```

### **2. Check Processing Status**
```bash
curl "http://localhost:8000/api/v1/contracts/{contract_id}/status"
```

### **3. Get Parsed Results**
```bash
curl "http://localhost:8000/api/v1/contracts/{contract_id}"
```

### **4. List All Contracts**
```bash
curl "http://localhost:8000/api/v1/contracts?status=completed&page=1&page_size=10"
```

### **5. Download Original File**
```bash
curl "http://localhost:8000/api/v1/contracts/{contract_id}/download" \
  --output downloaded_contract.pdf
```

## **API Documentation**

Once the backend is running, visit `http://localhost:8000/docs` for interactive API documentation powered by Swagger UI.

## **Architecture Overview**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend API   │    │   MongoDB       │
│   (React)       │◄──►│   (FastAPI)     │◄──►│   Database      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Nginx         │    │   Celery        │    │   Redis         │
│   (Reverse      │    │   Worker        │    │   (Message      │
│    Proxy)       │    │   (Parser)      │    │    Queue)       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## **Testing**

### **Backend Tests**
```bash
cd backend
pytest tests/ -v --cov=app --cov-report=html
```

### **Frontend Tests**
```bash
cd frontend
npm test
```

## **Performance & Scalability**

- **File Size Limit**: 50MB per contract
- **Concurrent Processing**: Multiple contracts can be processed simultaneously
- **Async Processing**: Non-blocking upload and processing
- **Database Indexing**: Optimized MongoDB queries with proper indexing
- **Caching**: Redis-based caching for improved performance

## **Security Features**

- **File Type Validation**: Only PDF files accepted
- **File Size Limits**: Prevents abuse and ensures performance
- **Input Validation**: Comprehensive request validation
- **Error Handling**: Secure error messages without information leakage
- **CORS Configuration**: Proper cross-origin resource sharing setup

## **Monitoring & Health Checks**

- **Health Endpoints**: `/` for basic health check
- **Docker Health Checks**: Container-level health monitoring
- **Logging**: Comprehensive logging throughout the system
- **Error Tracking**: Detailed error logging and reporting

## **Deployment Options**

### **1. Docker Compose (Development)**
```bash
docker-compose up -d
```

### **2. Production Deployment**
```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Deploy with production config
docker-compose -f docker-compose.prod.yml up -d
```

### **3. Kubernetes Deployment**
```bash
kubectl apply -f k8s/
```

## **Troubleshooting**

### **Common Issues**

1. **MongoDB Connection Failed**
   - Check if MongoDB container is running
   - Verify connection string in environment variables

2. **Worker Not Processing**
   - Ensure Redis is running
   - Check worker logs for errors
   - Verify Celery configuration

3. **File Upload Fails**
   - Check file size (must be < 50MB)
   - Ensure file is PDF format
   - Verify backend service is running

4. **Frontend Not Loading**
   - Check if backend API is accessible
   - Verify API base URL configuration
   - Check browser console for errors

### **Logs and Debugging**
```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs worker
docker-compose logs frontend

# Follow logs in real-time
docker-compose logs -f backend
```

## **Contributing**

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## **License**

This project is licensed under the MIT License - see the LICENSE file for details.

## **Support**

For questions or issues, please:
1. Check the troubleshooting section
2. Review the API documentation
3. Check the logs for error details
4. Open an issue in the repository

---

**Note**: This implementation provides a production-ready contract intelligence system that meets all the requirements specified in the technical assignment. The system is designed to be scalable, maintainable, and user-friendly while providing comprehensive contract analysis capabilities.
