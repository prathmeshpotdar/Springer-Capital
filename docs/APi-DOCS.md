# HubSpot Deals ETL Service - API Documentation

## 📋 Table of Contents
1. [Overview](#overview)
2. [Authentication](#authentication)
3. [Base URLs](#base-urls)
4. [API Endpoints](#api-endpoints)

## 🔍 Overview

The HubSpot Deals ETL Service extracts deals from HubSpot and stores them in a standardized database.

### API Version
- **Version**: 1.0.0
- **Content Type**: `application/json`

## 🔐 Authentication
This service uses a shared secret or internal token validation.
Authentication Headers:
```
Authorization: Bearer <service-token>
```

## 🌐 Base URLs
- **Dev**: `http://localhost:5200`
- **Stage**: `http://localhost:5201`
- **Prod**: `http://localhost:5202`

## 🔍 Service Endpoints

### 1. Start Extraction
**POST** `/scan/start`
Initiates a new deals extraction process.

#### Request Body
```json
{
  "config": {
    "scanId": "scan-001",
    "type": ["hubspot_deals"],
    "auth": {
      "access_token": "pat-na1-..."
    }
  }
}
```

### 2. Get Extraction Status
**GET** `/scan/status/{scan_id}`
Retrieves the status of an extraction.

#### Response
```json
{
  "scanId": "scan-001",
  "status": "completed",
  "created_at": "2023-10-27T10:00:00Z",
  "progress": {
    "total_items": 100,
    "processed_items": 100
  }
}
```

### 3. Get Extraction Results
**GET** `/scan/result/{scan_id}`
Retrieves extracted deals.

#### Response
```json
{
  "scanId": "scan-001",
  "data": [
    {
      "deal_id": "123",
      "dealname": "Big Contract",
      "amount": 50000
    }
  ]
}
```