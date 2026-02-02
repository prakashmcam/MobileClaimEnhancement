# Mobile Claims Image Quality Validation – Architecture

This document describes the solution architecture, components, and data flow for AI-powered image quality validation integrated into Mobile Claims processing.

## Solution Overview
- Validate uploaded claim images for blur, brightness, and resolution using TensorFlow.
- Prevent poor/unreadable images from entering the claims workflow, reducing rework and delays.
- Integrate seamlessly with the existing claims system and data stores.

## Architecture Diagram
See the detailed Azure topology in [.azure/architecture.copilotmd](../.azure/architecture.copilotmd). Use a Mermaid preview extension to render the diagram in VS Code.

## Components
- MobileClaims API (Azure App Service): Receives claim tickets and images; validates request and orchestrates storage + eventing.
- Image Quality AI Service (Azure Container App): TensorFlow-based microservice performing image quality assessment.
- Claims Integrator (Azure Functions): Event-driven processor to update claim state, route results to the existing claims system.
- Azure Storage (Blob): Durable storage for original images.
- Azure Service Bus: Decoupled event propagation between API, AI service, and integrator.
- Azure SQL Database: Stores claim records and image quality metadata.
- Azure Key Vault: Centralized secrets and keys management.
- Azure Application Insights: Telemetry, tracing, and anomaly detection.

## Data Flow
1. Mobile app uploads claim + images to MobileClaims API.
2. API stores images in Blob Storage and emits an "image.received" event to Service Bus.
3. AI Service consumes events, downloads images, evaluates quality (blur/brightness/resolution), and produces a quality score + reason codes.
4. Integrator consumes results, updates claim status (approved/reject-image/reupload-request), persists metadata in SQL, and notifies the existing claims system.
5. Observability via Application Insights; secrets via Key Vault; use system-managed identity for resource access.

## Non-Functional Considerations
- Reliability: Retries on Service Bus, idempotent processors.
- Scalability: Container App horizontal scaling on queue depth; Functions scale on triggers.
- Security: Managed identities, private access to storage, Key Vault integration.
- Compliance: Audit logs in SQL + Insights; image lifecycle policies.
- Performance: Async processing with thresholds; caching for model assets.

## Mapping to Solution Highlights
- Problem Details/Current Challenges: Mobile uploads may contain poor-quality images impacting processing.
- Solution Features: TensorFlow-based quality checks; automated validation; event-driven integration.
- Products/Process Impacted: Sites using Mobile Claims; upstream claims processing workflows.
- Value of Solution: Improved accuracy, reduced delays and rework; faster adjudication.
- Current Status & Next Steps: See README for summary and immediate actions.
