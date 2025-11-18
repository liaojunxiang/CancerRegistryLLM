# Cancer Registry Data Extraction API

This project provides a FastAPI-based API for extracting cancer registry data from patient reports using LlamaIndex. The application is containerized with Docker for easy deployment and scalability.

## Project Structure

```
.
├── api/
│   └── main.py         # FastAPI application
├── core_logic.py       # Core data extraction logic
├── utils/              # Utility modules
├── prompt/             # Prompt templates
├── Dockerfile          # Docker build definition
├── docker-compose.yml  # Docker Compose configuration
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## Getting Started

### Prerequisites

-   [Docker](https://docs.docker.com/get-docker/)
-   [Docker Compose](https://docs.docker.com/compose/install/) (usually included with Docker Desktop)

### Running the API

1.  **Build and run the container:**

    Open a terminal in the project root directory and run the following command:

    ```bash
    docker-compose up --build
    ```

    This command will build the Docker image based on the `Dockerfile` and start the FastAPI application. The API will be accessible at `http://localhost:8000`.

2.  **Access the API documentation:**

    Once the container is running, you can access the interactive API documentation (Swagger UI) by navigating to `http://localhost:8000/docs` in your web browser.

### Using the API

You can send requests to the `/process` endpoint to extract data.

**Example using `curl`:**

The following example shows how to send a POST request to the `/process` endpoint. You need to provide the `task_name`, `cancer_type`, and the `patient_data`.

```bash
curl -X 'POST' \
  'http://localhost:8000/process' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "task_name": "histology",
    "cancer_type": "lung",
    "patient_data": [
      {
        "ID": "Patient_123",
        "Reports": [
          {
            "Reports_Date": "2023-01-15",
            "Reports_Type": "Pathology",
            "Sentences": [
              "Microscopic examination reveals adenocarcinoma.",
              "The tumor is located in the upper lobe of the right lung."
            ]
          }
        ]
      }
    ],
    "model_name": "deepseek-r1-distill-llama-8b",
    "reranker_model": "BAAI/bge-reranker-v2-m3",
    "use_cot": true,
    "use_reranker": true,
    "top_k": 5
  }'
```

## Development

The `docker-compose.yml` is configured to mount the local project directory into the container. This means you can make changes to the code, and `uvicorn` will automatically reload the application.

