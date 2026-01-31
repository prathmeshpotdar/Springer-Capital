import unittest
from unittest.mock import MagicMock, patch
from services.api_service import APIService
from services.data_source import create_data_source
import logging

class TestHubSpotExtraction(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.CRITICAL)

    def test_api_service_get_data(self):
        service = APIService()
        with patch('requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {"results": [{"id": "123"}]}
            mock_get.return_value = mock_response

            data = service.get_data("fake_token")
            self.assertEqual(data["results"][0]["id"], "123")
            mock_get.assert_called_with(
                "https://api.hubapi.com/crm/v3/objects/deals",
                headers={
                    'Authorization': 'Bearer fake_token', 
                    'Content-Type': 'application/json'
                },
                params={
                    'limit': 100, 
                    'properties': 'dealname,amount,dealstage,closedate,pipeline,hubspot_owner_id', 
                    'archived': 'false'
                }
            )

    def test_data_source_extraction(self):
        job_config = {"organizationId": "org1"}
        auth_config = {"accessToken": "fake_token"}
        filters = {"scan_id": "test_scan", "properties": ["dealname"]}
        
        # Mock APIService
        with patch('services.data_source.APIService') as MockAPI:
            instance = MockAPI.return_value
            # Mock get_data response with two pages (second empty/no-cursor to stop)
            instance.get_data.side_effect = [
                {
                   "results": [
                        {
                            "id": "1", 
                            "properties": {"dealname": "Deal 1", "amount": "100"},
                            "createdAt": "2023-01-01T00:00:00Z"
                        },
                        {
                            "id": "2", 
                            "properties": {"dealname": "Deal 2", "amount": "200"},
                            "createdAt": "2023-01-02T00:00:00Z"
                        }
                    ],
                    "paging": {"next": {"after": "cursor123"}}
                },
                {
                   "results": [],
                   # No paging info
                }
            ]

            # Create data source generator
            source_funcs = create_data_source(job_config, auth_config, filters)
            resource = source_funcs[0]()
            
            # Iterate over DltResource
            records = list(resource)
            
            self.assertEqual(len(records), 2)
            
            # Fetch first record
            record1 = records[0]
            self.assertEqual(record1["id"], "1")
            self.assertEqual(record1["dealname"], "Deal 1")
            self.assertNotIn("properties", record1)
            self.assertEqual(record1["_source_service"], "hubspot_deals")
            
            # Fetch second record
            record2 = records[1]
            self.assertEqual(record2["id"], "2")
            
            # Verify APIService called correctly
            instance.get_data.assert_any_call(
                access_token="fake_token", 
                limit=100, 
                after=None
            )

if __name__ == '__main__':
    unittest.main()
