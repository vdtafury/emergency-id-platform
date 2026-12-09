# Federated Institution Adapters (Section 3 & 14.2)

- **4 Real Adapters:** `civil-registry/`, `hospital/`, `pharmacy/`, `insurance/` — each connected to its own PostgreSQL DB (`db-civil`, `db-hospital`, `db-pharmacy`, `db-insurance`) with Transactional Outbox publishing to Kafka.
- **5 Mock Adapters:** `social-security`, `traffic`, `education`, `social-services`, `tax` — demonstrate plug-and-play horizontal extensibility without redesigning the core platform.
