// Runs once when MongoDB container is first created.
// Creates indexes for common query patterns.

db = db.getSiblingDB("testing_framework");

db.createCollection("test_runs");
db.createCollection("test_cases");
db.createCollection("results");

db.test_runs.createIndex({ created_at: -1 });
db.test_runs.createIndex({ sprint_id: 1 });
db.test_runs.createIndex({ status: 1 });

db.test_cases.createIndex({ run_id: 1 });

db.results.createIndex({ run_id: 1 });
db.results.createIndex({ test_case_id: 1 });
db.results.createIndex({ passed: 1 });

print("MongoDB: collections and indexes created.");
