# 🗄️ HubSpot Deals - Database Schema

This document provides the database schema for the HubSpot Deals ETL service.

---

## 📋 Overview

The schema consists of two main tables:

1. **ScanJob** - Core scan job management and tracking (Standard)
2. **deals** - Storage for extracted HubSpot deals

---

## 🏗️ Table Schemas

### 1. ScanJob Table

**Purpose**: Core scan job management and status tracking

| **Column Name**         | **Type**    | **Constraints**           | **Description**                          |
|-------------------------|-------------|---------------------------|------------------------------------------|
| `id`                    | String      | PRIMARY KEY               | Unique internal identifier               |
| `scan_id`               | String      | UNIQUE, NOT NULL, INDEX   | External scan identifier                 |
| `status`                | String      | NOT NULL, INDEX           | pending, running, completed, failed, cancelled |
| `scan_type`             | String      | NOT NULL                  | Type of scan (hubspot_deals_extraction) |
| `config`                | JSON        | NOT NULL                  | Scan configuration and parameters        |
| `organization_id`       | String      | NULLABLE                  | Organization/tenant identifier           |
| `error_message`         | Text        | NULLABLE                  | Error details if scan failed            |
| `started_at`            | DateTime    | NULLABLE                  | When scan execution started             |
| `completed_at`          | DateTime    | NULLABLE                  | When scan finished                      |
| `total_items`           | Integer     | DEFAULT 0                 | Total items to process                  |
| `processed_items`       | Integer     | DEFAULT 0                 | Items successfully processed            |
| `failed_items`          | Integer     | DEFAULT 0                 | Items that failed processing            |
| `created_at`            | DateTime    | NOT NULL                  | Record creation timestamp               |
| `updated_at`            | DateTime    | NOT NULL                  | Record last update timestamp            |

---

### 2. Deals Table

**Purpose**: Store extracted HubSpot Deals data

| **Column Name**         | **Type**    | **Constraints**           | **Description**                          |
|-------------------------|-------------|---------------------------|------------------------------------------|
| `id`                    | VARCHAR     | PRIMARY KEY               | Internal UUID                            |
| `deal_id`               | VARCHAR     | INDEX, NOT NULL           | HubSpot Deal ID                          |
| `scan_job_id`           | VARCHAR     | FOREIGN KEY, NOT NULL     | Reference to scan_jobs.id               |
| `dealname`              | VARCHAR     |                           | Name of the deal                         |
| `amount`                | DECIMAL     |                           | Deal Amount                              |
| `dealstage`             | VARCHAR     | INDEX                     | Stage in pipeline                        |
| `closedate`             | TIMESTAMP   |                           | Close date                               |
| `pipeline`              | VARCHAR     |                           | Pipeline ID                              |
| `_extracted_at`         | TIMESTAMP   | NOT NULL                  | Extraction timestamp                     |
| `_scan_id`              | VARCHAR     | INDEX, NOT NULL           | ID of the scan run                       |
| `_tenant_id`            | VARCHAR     | INDEX                     | Tenant isolation ID                      |
| `created_at`            | TIMESTAMP   | NOT NULL                  | Record creation timestamp               |
| `updated_at`            | TIMESTAMP   | NOT NULL                  | Record last update timestamp            |

**SQL Definition:**
```sql
CREATE TABLE deals (
    id VARCHAR PRIMARY KEY,
    deal_id VARCHAR NOT NULL,
    scan_job_id VARCHAR NOT NULL REFERENCES scan_jobs(id),
    dealname VARCHAR,
    amount DECIMAL(20, 2),
    dealstage VARCHAR,
    closedate TIMESTAMP,
    pipeline VARCHAR,
    _extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    _scan_id VARCHAR NOT NULL,
    _tenant_id VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_deals_scan_job ON deals(scan_job_id);
CREATE INDEX idx_deals_tenant ON deals(_tenant_id);
CREATE INDEX idx_deals_stage ON deals(dealstage);
CREATE INDEX idx_deals_hubspot_id ON deals(deal_id);
```

---

## 🔗 Relationships

### Primary Relationships
```sql
-- ScanJob to Deals (One-to-Many)
scan_jobs.id ← deals.scan_job_id
```

### Cascade Behavior
- **DELETE ScanJob**: Cascades to delete all related deals.

---

## 📊 Common Queries

### Deals Analysis

```sql
-- Get all deals for a specific scan
SELECT dealname, amount, dealstage 
FROM deals 
WHERE _scan_id = 'scan-001';

-- Total Amount by Stage
SELECT dealstage, SUM(amount) as total_amount
FROM deals
WHERE _tenant_id = 'tenant-A'
GROUP BY dealstage;
```