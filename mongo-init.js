// MongoDB initialization script
db = db.getSiblingDB('contracts_db');

// Create collections
db.createCollection('contracts');
db.createCollection('contract_processing_status');

// Create indexes for better performance
db.contracts.createIndex({ "contract_id": 1 }, { unique: true });
db.contracts.createIndex({ "upload_date": -1 });
db.contracts.createIndex({ "status": 1 });
db.contracts.createIndex({ "confidence_score": -1 });

db.contract_processing_status.createIndex({ "contract_id": 1 }, { unique: true });

print('✅ MongoDB initialized successfully');
