# 📋 HubSpot - Integration with HubSpot CRM API

This document explains the HubSpot CRM REST API endpoints required by the HubSpot Service to extract Deals data from HubSpot instances.

---

## 📋 Overview

The HubSpot Service integrates with HubSpot CRM API v3 endpoints to extract Deals information. Below are the required and optional endpoints:

### ✅ **Required Endpoint (Essential)**
| **API Endpoint**                    | **Purpose**                          | **Version** | **Required Permissions** | **Usage**    |
|-------------------------------------|--------------------------------------|-------------|--------------------------|--------------|
| `/crm/v3/objects/deals`    | Search and list Deals           | v3 | `crm.objects.deals.read`      | **Required** |

### 🎯 **Recommendation**
**Start with only the required endpoint.** The `/crm/v3/objects/deals` endpoint provides all essential deals data needed for extraction.

---

## 🔐 Authentication Requirements

### **Private App Access Token Authentication**
```http
Authorization: Bearer <YOUR_ACCESS_TOKEN>
Content-Type: application/json
```

### **Required Permissions (Scopes)**
- **crm.objects.deals.read**: Read access to deals.

---

## 🌐 HubSpot API Endpoints

### 🎯 **PRIMARY ENDPOINT (Required for Basic Deals Extraction)**

### 1. **Search Deals** - `/crm/v3/objects/deals` ✅ **REQUIRED**

**Purpose**: Get paginated list of all deals.

**Method**: `GET`

**URL**: `https://api.hubapi.com/crm/v3/objects/deals`

**Query Parameters**:
```
?limit=100&after=[paging_token]&properties=dealname,amount,dealstage,closedate&archived=false
```

**Request Example**:
```http
GET https://api.hubapi.com/crm/v3/objects/deals?limit=10&properties=dealname,amount,dealstage
Authorization: Bearer pat-na1-blablabla
Content-Type: application/json
```

**Response Structure**:
```json
{
  "results": [
    {
      "id": "1234567890",
      "properties": {
        "amount": "1500.00",
        "closedate": "2019-12-07T16:50:06.678Z",
        "createdate": "2019-12-07T16:50:06.678Z",
        "dealname": "Custom Deal Name",
        "dealstage": "presentationscheduled",
        "hs_lastmodifieddate": "2019-12-07T16:50:06.678Z",
        "pipeline": "default"
      },
      "createdAt": "2019-12-07T16:50:06.678Z",
      "updatedAt": "2019-12-07T16:50:06.678Z",
      "archived": false
    }
  ],
  "paging": {
    "next": {
      "after": "NTI1Cg",
      "link": "https://api.hubapi.com/crm/v3/objects/deals?limit=10&after=NTI1Cg"
    }
  }
}
```

**✅ This endpoint provides ALL the default fields:**
- `id`: The unique identifier for the deal.
- `properties`: A map of property values (dealname, amount, dealstage, closedate, etc.).
- `createdAt`, `updatedAt`: Timestamps.

**Rate Limit**: 100 requests per 10 seconds (varies by account tier).

---

## 📊 Data Extraction Flow

### 🎯 **SIMPLE FLOW**

### **Single Endpoint Approach - `/crm/v3/objects/deals` Only**
```python
def extract_all_deals_simple():
    """Extract all deals using only the /crm/v3/objects/deals endpoint"""
    after = None
    limit = 100
    all_deals = []
    
    while True:
        params = {
            "limit": limit,
            "properties": ["dealname", "amount", "dealstage", "closedate"]
        }
        if after:
            params["after"] = after

        response = requests.get(
            "https://api.hubapi.com/crm/v3/objects/deals",
            params=params,
            headers=auth_headers
        )
        
        data = response.json()
        results = data.get("results", [])
        
        if not results:
            break
            
        all_deals.extend(results)
        
        # Check for pagination
        paging = data.get("paging", {})
        if "next" in paging:
            after = paging["next"]["after"]
        else:
            break
    
    return all_deals
```

---

## ⚡ Performance Considerations

### **Rate Limiting**
- **Standard Limit**: 100 req/10s (Basic), higher for Pro/Enterprise.
- **Best Practice**: Implement retries with exponential backoff for 429 Too Many Requests.

### **Batch Processing**
- **Recommended Batch Size**: 100 deals per request.

### **Error Handling**
```http
# Rate limit exceeded
HTTP/429 Too Many Requests
Retry-After: 600

# Authentication failed  
HTTP/401 Unauthorized

# Insufficient permissions
HTTP/403 Forbidden
```

---

## 📞 Support Resources

- **HubSpot API Documentation**: [https://developers.hubspot.com/docs/api/crm/deals](https://developers.hubspot.com/docs/api/crm/deals)