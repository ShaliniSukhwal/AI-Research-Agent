# AI Research Agent

An AI-powered multi-agent research assistant built using **Python, FastAPI, React, LangGraph, Google Gemini, PostgreSQL, ChromaDB, and Model Context Protocol (MCP)**.

The application uses document-based retrieval, AI reasoning, web search, and data analysis to answer research questions with relevant source references.

## Key Features

### 1. AI-Powered Multi-Agent Research
- LangGraph-based agent orchestration
- Google Gemini LLM integration
- Intelligent routing between research workflows
- Document-first research with web search fallback
- Structured research answers with available sources

### 2. Retrieval-Augmented Generation (RAG)
- Admin-only PDF, DOCX, and TXT document uploads
- Document parsing and text extraction
- Document chunking and embedding generation
- ChromaDB vector storage
- Semantic similarity search
- Context-based answer generation
- Original document filename references

### 3. PII Masking & Data Protection
- Personally Identifiable Information (PII) masking during ingestion
- Sensitive information detection before vector indexing
- Masked text stored in ChromaDB
- Original uploaded file cleanup after successful indexing
- Quarantine of historical uploaded files
- PII migration and audit utilities
- Reduced exposure of sensitive information in retrieved context

PII masking is a protective measure and does not guarantee detection of every possible sensitive data pattern.

### 4. Authentication & Authorization
- JWT-based user authentication
- Password hashing
- Role-Based Access Control (RBAC)
- Admin and User roles
- Protected API endpoints
- PostgreSQL-backed user accounts
- User-specific chat ownership

### 5. Admin Dashboard
- Admin-only document uploads
- User account management
- Create and manage users
- Access-controlled administration

### 6. Safety & Security
- Research safety guardrails
- Prompt-injection protection mechanisms
- Input and file validation
- Authentication and authorization checks
- File size and extension restrictions
- Error handling
- Environment-based secret configuration

### 7. Data Analysis MCP
- Dedicated MCP server using the MCP Python SDK
- MCP client-server communication through stdio
- CSV and XLSX data processing
- Dataset summaries
- Numeric statistics: count, sum, average, minimum, maximum
- LangGraph-based MCP routing
- Readable results in React Chat

Currently, datasets must be available on the backend server. Admin CSV/Excel upload through the UI is a planned enhancement.

### 8. React Frontend
- React and Vite
- Login interface
- Research chat interface
- Chat history
- Markdown-formatted responses
- Source references
- Admin dashboard

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python, JavaScript |
| Backend | FastAPI, Uvicorn |
| Frontend | React, Vite, HTML, CSS |
| LLM | Google Gemini |
| Agent Framework | LangGraph |
| LLM Integration | LangChain |
| Relational Database | PostgreSQL |
| Vector Database | ChromaDB |
| Retrieval | RAG, Embeddings, Semantic Search |
| MCP | Model Context Protocol, Python MCP SDK |
| Data Analysis | CSV, OpenPyXL |
| Authentication | JWT, Password Hashing, RBAC |
| Version Control | Git, GitHub |

## System Architecture

```text
React Frontend
      |
      v
FastAPI Backend
      |
      v
JWT Authentication
      |
      v
LangGraph Research Workflow
      |
      v
Safety Guardrail
      |
      v
Request Router
      |
      +---------------------------+
      |                           |
      v                           v
Document Research Agent     Data Analysis Agent
      |                           |
      v                           v
RAG Retrieval                 MCP Client
      |                           |
      v                           v
ChromaDB                    Data Analysis MCP
      |                           |
      v                           v
Relevant Document Chunks     CSV / XLSX Dataset
      |
      v
Sufficient Information?
      |
   +--+--+
   |     |
  Yes    No
   |     |
   |     v
   |   Web Search Agent
   |     |
   +--+--+
      |
      v
Final Research Answer
      |
      v
Answer + Source References
      |
      v
React Chat
```

## Document Ingestion Workflow

```text
Admin Uploads Document
         |
         v
File Validation
         |
         v
Text Extraction
         |
         v
PII Detection & Masking
         |
         v
Document Chunking
         |
         v
Embedding Generation
         |
         v
ChromaDB Vector Index
         |
         v
Document Available for Research
```

## Project Structure

```text
AI-Research-Agent/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   ├── dependencies.py
│   │   │   └── security.py
│   │   ├── database/
│   │   │   └── connection.py
│   │   ├── mcp_servers/
│   │   │   └── data_analysis_server.py
│   │   ├── models/
│   │   │   ├── chat.py
│   │   │   └── user.py
│   │   ├── routes/
│   │   │   ├── admin.py
│   │   │   ├── chats.py
│   │   │   ├── documents.py
│   │   │   ├── research.py
│   │   │   └── web.py
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── document_service.py
│   │   │   ├── guardrail_service.py
│   │   │   ├── llm_service.py
│   │   │   ├── mcp_client_service.py
│   │   │   ├── pii_service.py
│   │   │   ├── rag_service.py
│   │   │   ├── research_graph.py
│   │   │   ├── research_service.py
│   │   │   ├── vector_service.py
│   │   │   └── web_service.py
│   │   └── main.py
│   └── scripts/
│       ├── create_admin.py
│       ├── create_chat_tables.py
│       └── reset_admin_password.py
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── AdminDashboard.jsx
│   │   ├── Chat.jsx
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── tests/
│   └── test_security.py
├── test_mcp_client.py
├── audit_pii.py
├── migrate_pii.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation & Setup

### Prerequisites

- Python and pip
- Node.js and npm
- PostgreSQL
- Google Gemini API credentials
- Web search API credentials
- Git

### Step 1: Clone Repository

```bash
git clone https://github.com/ShaliniSukhwal/AI-Research-Agent.git
cd AI-Research-Agent
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv
```

Activate on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Backend Dependencies

```bash
pip install -r requirements.txt
```

The requirements file contains the Python packages from the development environment and may need further cleanup.

### Step 4: Configure Environment Variables

Create a `.env` file in the project root.

Configure the required credentials for:

- Google Gemini API
- Web search API
- PostgreSQL database connection
- JWT authentication secret

Use the variable names expected by the backend configuration.

**Never commit API keys, database passwords, or the `.env` file to GitHub.**

### Step 5: Configure PostgreSQL

1. Install and start PostgreSQL.
2. Create the application database.
3. Configure its connection in the environment.
4. Initialize the required database tables.
5. Create the initial admin account using the backend scripts.

Database initialization depends on the existing application configuration and scripts.

### Step 6: Start FastAPI Backend

From the project root:

```powershell
python -m uvicorn backend.app.main:app --reload --port 8001
```

API documentation:

http://127.0.0.1:8001/docs

### Step 7: Install Frontend Dependencies

Open a new terminal:

```powershell
cd frontend
npm install
```

### Step 8: Start React Frontend

```powershell
npm run dev
```

Open the URL shown in the terminal, typically:

http://localhost:5173

Keep both backend and frontend servers running.

## Example Research Queries

### Document Research

**Question:**

```text
Which technologies are used in AI Research Agent?
```

The system retrieves relevant document content and provides an answer with available source references.

### Data Analysis

**Question:**

```text
What is the average Salary in employees.csv?
```

**Example Response:**

```text
Statistics for employees.csv

Column: Salary
Total Records: 3
Average: 40,000.00
Sum: 120,000.00
Minimum: 30,000.00
Maximum: 50,000.00
```

### Web Research

**Question:**

```text
What are the latest developments in generative AI?
```

The system can use web search when sufficient information is not available in indexed documents.

## User Roles & Permissions

| Feature | Admin | User |
|---|---|---|
| Login | Yes | Yes |
| Ask Research Questions | Yes | Yes |
| Document-Based Search | Yes | Yes |
| Web Research | Yes | Yes |
| View Source References | Yes | Yes |
| Upload Documents | Yes | No |
| Manage Users | Yes | No |
| Analyze Available Datasets | Yes | Yes |

## API Overview

The backend includes routes for:

- Authentication and current-user information
- Admin user management
- Admin document upload
- Document search
- Research question answering
- Chat and message history
- Web research

Interactive API documentation is available through FastAPI Swagger UI at `/docs`.

## Testing

The project includes tests and utilities for:

- Authentication and access control
- Prompt-injection handling
- Research safety
- MCP client-server communication
- PII auditing and migration

Example commands:

```powershell
python -m pytest tests
```

```powershell
python test_mcp_client.py
```

Some tests may require running services, valid environment configuration, and local test datasets.

## Current Limitations

- Data Analysis MCP currently uses backend-accessible CSV/XLSX datasets.
- User-facing PDF and Excel report downloads are not implemented.
- Admin CSV/Excel upload through the UI is not implemented.
- Source page references depend on the available document metadata.
- Additional deployment, dependency, and security verification is required before production use.

## Future Enhancements

- Admin-only CSV/XLSX upload
- Research Report MCP Server
- PDF research report generation
- Excel export
- Download buttons in React Chat
- Additional MCP tools
- Improved data visualization
- Expanded automated tests
- Production deployment configuration

## Key Learnings

- Building multi-agent systems with LangGraph
- Integrating Google Gemini with FastAPI
- Implementing Retrieval-Augmented Generation
- Working with ChromaDB and embeddings
- Building real MCP client-server integrations
- Developing JWT authentication and RBAC
- Designing secure document ingestion workflows
- Implementing PII masking and safety guardrails
- Integrating React with Python backend APIs
- Managing application data using PostgreSQL

## Author

**Shalini Sukhwal**

[GitHub Profile](https://github.com/ShaliniSukhwal)

[AI Research Agent Repository](https://github.com/ShaliniSukhwal/AI-Research-Agent)