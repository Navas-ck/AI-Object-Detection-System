# AI Product Verification Service

This project is an AI-powered microservice that verifies product images against provided product details. It uses a FastAPI backend with Hugging Face models for image analysis and text comparison, a MongoDB database for storage, and a Streamlit frontend for user interaction. It also features real-time status updates via WebSockets.

## Features

*   **Product Verification API**: Analyzes an uploaded image and compares it with a product description to verify if they match.
*   **Real-time Updates**: Uses WebSockets to stream processing status (Queued -> Processing -> Completed/Failed).
*   **MongoDB Integration**: Stores request metadata and results.
*   **Streamlit Dashboard**: A user-friendly interface to test the verification process.

## Prerequisites

*   **Python 3.8+**
*   **MongoDB**: Ensure you have a MongoDB instance running locally (default: `mongodb://localhost:27017`) or configured in your environment.

## Setup Instructions

1.  **Clone or Download the Repository**
    Navigate to the project directory:
    ```bash
    cd <project-directory>
    ```

2.  **Create a Virtual Environment (Recommended)**
    ```bash
    # Windows
    python -m venv venv
    venv\Scripts\activate

    # macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

## Running the Application

### 1. Start the Backend Server (FastAPI)
Run the following command to start the FastAPI server with hot-reloading:
```bash
python -m uvicorn app.main:app --reload
```
The API will be available at `http://localhost:8000`.

### 2. Start the Frontend (Streamlit)
Open a new terminal, activate the environment, and run:
```bash
streamlit run streamlit_app.py
```
The application will open in your browser at `http://localhost:8501`.

## API Documentation

### 1. Verify Product
Initiates the verification process.

*   **Endpoint**: `POST /verify_product`
*   **Content-Type**: `multipart/form-data`
*   **Parameters**:
    *   `image` (File): The product image file (JPEG/PNG).
    *   `productInfo` (String): A JSON string containing product details (e.g., `{"name": "...", "description": "..."}`).

**Example Request (cURL):**
```bash
curl -X 'POST' \
  'http://localhost:8000/verify_product' \
  -H 'accept: application/json' \
  -H 'Content-Type: multipart/form-data' \
  -F 'image=@path/to/your/image.jpg' \
  -F 'productInfo={"name": "Nike Shoes", "description": "Red running shoes with white logo"}'
```

**Response:**
```json
{
  "requestIdentifier": "unique-uuid-string",
  "message": "Verification started.",
  "status_endpoint": "/response/unique-uuid-string"
}
```

### 2. Get Verification Result
Retrieves the status and result of a specific verification request.

*   **Endpoint**: `GET /response/{requestIdentifier}`

**Example Request:**
```bash
curl http://localhost:8000/response/unique-uuid-string
```

**Response (Completed):**
```json
{
  "requestIdentifier": "unique-uuid-string",
  "status": "completed",
  "result": {
    "matchedStatus": "Match",
    "description": "The image matches the description provided."
  }
}
```

### 3. WebSocket Status Stream
Connect to receive real-time updates for a request.

*   **Endpoint**: `ws://localhost:8000/stream_response/{requestIdentifier}`
*   **Messages**: JSON objects with `status` ("processing", "thinking", "completed", "failed") and `message`/`result`.

## Project Structure

```
├── app/
│   ├── routers/
│   └── services/
├── requirements.txt
└── README.md
```
