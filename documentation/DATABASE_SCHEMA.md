# AquaSense Database Schema & Entities

Primary RDBMS: **MySQL 8.0** (`utf8mb4_unicode_ci`, `STRICT_TRANS_TABLES`). Provision via `scripts/mysql_setup.sql`.

## Core Entity Groups
1. **Identity & RBAC (`apps.accounts`)**: `User`, `Role`, `Permission`, `RolePermission`, `UserRole`.
2. **Geographical Hierarchy (`apps.geography`)**: `Organization`, `District`, `City`, `DistributionZone`, `Locality`.
3. **Water Infrastructure (`apps.infrastructure`)**: `Reservoir`, `StorageTank`, `PumpingStation`, `Pipeline`, `Household`, `WaterMeter`, `WaterSupplyRecord`, `PipelineInspection`, `WorkOrder`, `MaintenanceRecord`.
4. **Operational Readings (`apps.readings`)**: `DataSource`, `IngestionJob`, `MeterReading` (indexed on `(meter, -reading_timestamp)` and `(zone, -reading_timestamp)` with unique `idempotency_key`), `ConsumptionRecord`.
5. **Medallion Warehouse & ML (`apps.intelligence`)**: `PipelineExecution`, `DataQualityResult`, `BronzeMeterReading`, `SilverMeterReading`, `GoldConsumptionAggregate`, `LeakageIncident`, `AnomalyDetectionResult`, `ForecastResult`.
6. **Governance & Operations (`apps.operations`)**: `Alert`, `Notification`, `Complaint`, `AuditLog`.
