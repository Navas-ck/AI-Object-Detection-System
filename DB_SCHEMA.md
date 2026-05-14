# MongoDB Schema Design

The application uses a single collection named `requests` to track product verification processes.

## Collection: `requests`

Stores all information regarding a verification request, including input data, processing status, and final results.

### Document Structure

```json
{
  "_id": ObjectId("..."),
  "requestIdentifier": "String (UUID) - Unique ID for the request",
  "status": "String - Current state (pending, processing, thinking, completed, failed)",
  "created_at": "Date - Timestamp of request creation",
  "image_filename": "String - Name of the uploaded image file",
  "product_info": {
    "productName": "String - Name of the product",
    "description": "String - Description for matching",
    "purchasedDate": "String (Optional)",
    "warranty": "String (Optional)",
    "...": "Any other key-value pairs"
  },
  "result": {
    "requestIdentifier": "String (UUID)",
    "productIdentifier": "String (UUID) - Generated ID for the product result",
    "matchedStatus": "Boolean - True if image matches description, else False",
    "description": "String - AI explanation of the match result"
  },
  "error": "String (Optional) - Error message if status is 'failed'"
}
```

### Indexes
- Unique Index on `requestIdentifier` for fast lookups.
