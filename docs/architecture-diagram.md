# System Architecture Diagram

This diagram visualizes the components of the Distributed Job Scheduler Platform and how data flows between them.

```mermaid
graph TD
    %% User/Client
    Client[React Dashboard Frontend]
    
    %% API Tier
    subgraph APITier [REST & WebSockets Layer]
        APIInstance1[FastAPI API Service Node 1]
        APIInstance2[FastAPI API Service Node 2]
    end
    
    %% Cache & Sync Tier
    subgraph LockTier [Distributed Sync & Pub/Sub]
        Redis[(Redis Cache & Pub/Sub)]
    end
    
    %% DB Tier
    subgraph DbTier [State Store]
        DB[(PostgreSQL Database)]
    end
    
    %% Worker Tier
    subgraph WorkerTier [Polling Scheduler Engine]
        Worker1[Worker Service Daemon Node 1]
        Worker2[Worker Service Daemon Node 2]
    end
    
    %% AI Integration
    subgraph AIService [AI Analysis]
        Claude[Anthropic Claude API]
    end

    %% Client Interactions
    Client -- "1. REST API (CRUD, Telemetry)" --> APITier
    Client -- "2. WS connection (Dashboard)" --> APITier
    
    %% API Interactions
    APITier -- "3. Read/Write State" --> DB
    APITier -- "4. Idempotency Keys & Pub/Sub" --> Redis
    
    %% Worker Interactions
    WorkerTier -- "5. CLAIM jobs (SKIP LOCKED)" --> DB
    WorkerTier -- "6. Heartbeat status updates" --> DB
    WorkerTier -- "7. Publish state change events" --> Redis
    WorkerTier -- "8. Asynchronous analysis query" --> Claude
    
    %% Redis Pub/Sub back to API
    Redis -- "9. Forward events to WS subscribers" --> APITier
```

## Component Details

1. **React Dashboard Frontend:** Renders UI components (Queue Controller, Job Ledger, Worker Monitor, DLQ triage board). Maintains a stateful WebSocket connection to the API cluster for real-time telemetry updates.
2. **FastAPI API Service (Stateless):** Exposes JWT-secured REST APIs. Validates `Idempotency-Key` headers against Redis. Spawns background tasks that subscribe to Redis Pub/Sub channels to broadcast job executions and worker check-ins back to connected UI WebSocket clients. Can be scaled horizontally.
3. **Redis Service:** Acts as an active-record storage for idempotency lock states and operates as a message broker (via Pub/Sub) to broadcast updates to multiple API cluster instances.
4. **PostgreSQL Database:** The single source of truth for configuration and scheduled state. Contains complex indexes (composite, partial, and unique constraints) to optimize job query CLAIM lookups.
5. **Worker Service Daemon:** Standalone background processor. Registers itself and periodically writes heartbeat checks. Uses a polling loop to atomically query PostgreSQL using `SELECT ... FOR UPDATE SKIP LOCKED` to prevent race conditions. Runs in-flight tasks asynchronously.
6. **Anthropic Claude API:** Evaluates failed stack traces and error statements asynchronously to construct plain-English diagnoses and proposed resolutions.
