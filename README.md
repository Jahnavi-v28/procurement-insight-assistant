# Procurement Insight Assistant

## About the Project:
  The Procurement Insight Assistant is a Python-based application that answers questions about supplier information using natural language.

Instead of manually checking the supplier CSV file, a user can ask questions such as:
- Which suppliers in APAC have a risk score above 7?
- Which contracts are expiring in the next 6 months?
- Show the top 3 suppliers with the highest risk scores.
- Which suppliers belong to the Electronics category?

The application processes the question, finds the matching supplier records and uses a language model to generate an answer based on those records.

Technologies Used:
- Python – Main programming language.
- Pandas – For loading, processing and filtering supplier data.
- FastAPI – For creating the REST API.
- Ollama – For running the language model locally.
- Llama 3.2 (3B) – Used to understand questions and generate answers.

I used a structured-query approach instead of embeddings and a vector database.

The supplier dataset contains structured fields such as region, category, risk score and contract end date. These fields can be filtered and compared directly using Python and Pandas.

This approach was suitable for the size and structure of the provided dataset. It also allows the application to retrieve actual matching records before sending them to the LLM, rather than relying on the model to guess which suppliers match a question.

## How it works
The project is divided into four Python files:

### 1. data.py
Loads the supplier information from the CSV file, cleans the data, converts numbers and dates into the required formats and assigns an ID to each supplier.

### 2. search.py
Applies the filters to the supplier dataset. It handles filtering by region, category, risk score and contract dates. It also supports sorting, limiting results and displaying warnings for missing contract dates or incomplete date coverage.

### 3. llm.py
Connects the application to Ollama. The LLM is used in two steps:
- First, it converts the user's question into structured JSON filters.
- Next, it generates a readable answer using only the matching supplier records.
The actual filtering is performed using Python and Pandas.

### 4. main.py
Uses FastAPI to expose the application through a POST /ask endpoint. It receives the user's question and returns the answer along with the record IDs, filters and warnings.

## Handling Missing or Unsupported Information

A few checks are included to prevent the application from generating answers without supporting data.
- If no supplier records match the question, the application returns NOT_FOUND without making a second LLM call.
- If a supplier has no contract end date, it is excluded from date-range comparisons and a warning is displayed.
- If the requested date range extends beyond the latest contract date available in the dataset, the application mentions this limitation in its response.
- The LLM is instructed to use only the retrieved supplier records and not invent information.
- The dataset contains only current price index values and no historical price records. Therefore, actual pricing trends cannot be determined.

For the ambiguous time-range requirement, I chose to show a warning when the requested period extends beyond the available data instead of assuming that no contracts expire during the uncovered period.

## Setup and Running the Project

### 1. Clone the repository

    git clone YOUR_GITHUB_REPOSITORY_URL
    cd procurement-insight-assistant

### 2. Install the required packages

    pip install -r requirements.txt

### 3. Install and set up Ollama

Make sure Ollama is installed and running.

Download the Llama 3.2 model:

    ollama pull llama3.2:3b

### 4. Start the FastAPI application

    uvicorn main:app --reload

### 5. Test the API

Open the following URL in your browser:

    http://127.0.0.1:8000/docs

Use the POST `/ask` endpoint to submit questions.

Example request:

    {
      "question": "Which suppliers have a risk score above 7?"
    }

The API returns the generated answer, supplier record IDs, extracted filters and any warnings.

### LLM Limitations

During testing, I noticed that the local Llama 3.2 (3B) model sometimes omitted supplier records while generating answers, even when Python had correctly retrieved all the matching records. In some cases, it also misunderstood the filters extracted from the question.

This is one of the reasons I chose to keep the actual data processing in Python rather than depending entirely on the LLM.

Python and Pandas handle filtering, sorting and retrieving supplier records. Ollama is used to understand natural-language questions and generate readable responses based on the retrieved data.

My intention was to use Python for processing and Ollama for communication, rather than allowing the LLM to make all the data-related decisions. This reduces the risk of incorrect results, although the LLM can still make mistakes when interpreting questions or generating answers.

## What I Would Improve With More Time

- Add automated tests for different types of questions and edge cases.
- Improve how the application handles more complex natural-language questions.
- Add stronger validation for the input data and extracted filters.
- Explore embeddings and a vector database if the dataset becomes larger or contains more unstructured information.
- Improve the LLM's accuracy and reliability so that it consistently generates complete and correct answers from the records retrieved by Python.

## AI Tools Used

The basic idea and approach for this project were mine. I wanted to keep the application simple rather than introduce unnecessary frameworks or components.
I had previously worked with Ollama in another project. When I explored learning LLMs using OpenAI APIs, I found that API credits required payment. Since I was learning, I decided to use Ollama and a locally running model instead.
My approach was to use **Python for thinking and processing, and Ollama for understanding questions and communicating answers**. I wanted Python to handle the actual filtering and comparison of supplier records because I felt this would be more reliable than depending on the LLM to make those decisions. This also helped reduce the chances of hallucinated answers.

I used AI tools during development in the following ways:

- **Claude:** Helped me identify possible improvements in the project, particularly in prompt instructions and using JSON to structure communication between the LLM and Python.
- **ChatGPT:** Helped me understand the complete code, explain individual functions, debug issues and review the project structure.
- **Ollama (Llama 3.2):** Used as the local LLM to convert natural-language questions into JSON filters and generate answers using the retrieved supplier records.

I used these tools as assistance during development, but I made the decisions about the overall approach and worked through the implementation to understand how each part functions.

## Project Structure

    procurement-insight-assistant/
    │
    ├── main.py
    ├── llm.py
    ├── data.py
    ├── search.py
    ├── suppliers.csv
    ├── requirements.txt
    ├── architecture.png
    ├── sample_qa.md
    └── README.md

## Note

This project uses a local language model through Ollama. Supplier data is retrieved using structured filters in Python and Pandas, and the LLM generates answers using the matching records.
