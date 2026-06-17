db = db.getSiblingDB("transactions");
db.createCollection("raw_transactions");
db.createCollection("enriched_transactions");
db.createCollection("validated_transactions");
db.createCollection("dead_letter_events");
for (const name of ["raw_transactions", "enriched_transactions", "validated_transactions", "dead_letter_events"]) {
  db[name].createIndex({ transaction_id: 1 });
  db[name].createIndex({ customer_id: 1 });
  db[name].createIndex({ correlation_id: 1 });
  db[name].createIndex({ event_time: 1 });
  db[name].createIndex({ decision: 1 });
}
