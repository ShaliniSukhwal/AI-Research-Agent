
# AI Research Agent — High-Level Design (HLD)

## 1. Project Overview

AI Research Agent is a secure, multi-agent research application built using Python, FastAPI, LangGraph, Google Gemini, and React.js.

The system allows authenticated users to ask research questions and receive answers from uploaded documents and web search.

The application prioritizes authorized internal documents. If the documents do not contain sufficient information, the system performs a web search.

## 2. User Roles

### Admin
- Login securely.
- Create and delete user accounts.
- Upload and manage documents.
- Assign document access permissions to users.
- Access the admin dashboard.

### User
- Login securely.
- Ask research questions.
- Search authorized uploaded documents.
- Receive web-based research answers when necessary.
- View research sources and chat history.

## 3. Core Features

1. Role-Based Access Control (RBAC).
2. Database-backed authentication.
3. Initial admin creation through a secure script.
4. Admin-only document uploads.
5. Document ingestion with PII masking.
6. Vector storage and retrieval using ChromaDB.
7. Document-first RAG with web search fallback.
8. LangGraph multi-agent research workflow.
9. Google Gemini with a secondary fallback LLM.
10. MCP tool integration with permission checks.
11. Safety guardrails and prompt-injection protection.
12. Context-window and token usage management.
13. Error handling and logging.
14. React.js frontend.
15. Source references and persistent chat history.

## 4. Supported Documents

Initial supported formats:
- PDF
- DOCX
- TXT
- CSV
- XLSX

Additional document formats can be added later.



## 5. High-Level System Architecture

React Frontend
      |
      v
FastAPI Backend
      |
      +---- Authentication & RBAC
      |
      +---- PostgreSQL
      |       - Users and roles
      |       - Document permissions
      |       - Chat history
      |
      v
LangGraph Research Workflow
      |
      +---- Coordinator Agent
      |
      +---- Document Research Agent
      |          |
      |          v
      |       ChromaDB (RAG)
      |
      +---- Web Research Agent
      |          |
      |          v
      |       Tavily / Web Search
      |
      +---- Analysis Agent
      |
      +---- Response Agent
      |
      +---- MCP Tools (permission controlled)
      |
      v
Primary LLM (Google Gemini)
      |
      +---- Fallback LLM (on supported failures)
      |
      v
Final Answer with Sources

Cross-cutting services:
- Safety guardrails and PII protection
- Token and context-window management
- Error handling and logging


## 6. Request-Response Workflow

1. User logs in through the React frontend.
2. FastAPI authenticates the user and validates the access token.
3. User submits a research question.
4. FastAPI validates the request and starts the LangGraph workflow.
5. The Coordinator Agent routes the request to document research.
6. The Document Research Agent retrieves relevant chunks from ChromaDB, enforcing document access permissions.
7. The system evaluates whether retrieved evidence is sufficient.
8. If appropriate and necessary, the Web Research Agent searches public sources.
9. The Analysis Agent evaluates the retrieved evidence.
10. The Response Agent generates an answer with source references.
11. FastAPI returns the response and saves the chat history in PostgreSQL.
12. React displays the final answer.

Security and reliability checks apply throughout the workflow.



## 8. Document Ingestion and RAG Architecture

### 8.1 Document Upload
- Only authorized Admin users can upload documents.
- Supported formats: PDF, DOCX, TXT, CSV, XLSX.
- Validate file type, size, and content.
- Store document metadata and access permissions in PostgreSQL.

### 8.2 Document Processing
1. Extract text using format-specific parsers.
2. Detect and mask sensitive PII.
3. Clean and normalize extracted text.
4. Split text into manageable chunks.
5. Generate embeddings for each chunk.
6. Store embeddings and source metadata in ChromaDB.
7. Track document processing status and errors.

### 8.3 Document Retrieval
1. Authenticate the user.
2. Determine authorized document IDs from PostgreSQL.
3. Convert the research question into an embedding.
4. Search ChromaDB using authorized document filters.
5. Retrieve relevant chunks with source references.
6. Evaluate whether the retrieved evidence is sufficient.
7. Generate a grounded answer or request additional research.

### 8.4 Security
- Enforce document-level access permissions on the backend.
- Never retrieve unauthorized document content.
- Protect sensitive information during ingestion and retrieval.
- Prevent untrusted document text from overriding system instructions.

### 8.5 Technology
- Vector Database: ChromaDB
- Metadata Database: PostgreSQL
- Retrieval Method: Semantic Search
- Generation: Google Gemini with configured fallback


## 9. Database, Authentication and RBAC

### 9.1 PostgreSQL Database
PostgreSQL stores structured application data.

Main tables:
- users
- documents
- document_permissions
- chats
- messages

### 9.2 Authentication
- Users log in using email and password.
- Passwords are securely hashed using Argon2id.
- FastAPI validates credentials against PostgreSQL.
- Successful login issues a signed JWT access token.
- Protected endpoints validate the token and account status.

### 9.3 Role-Based Access Control
Two roles are supported:

Admin:
- Create and delete users.
- Upload and manage documents.
- Assign document access permissions.
- Access the admin dashboard.

User:
- Ask research questions.
- Access only authorized documents.
- View their own chat history.

### 9.4 Initial Admin Creation
- The initial admin is created through a secure script.
- No public admin registration endpoint.
- Admin credentials are not hardcoded.
- Duplicate admin creation is prevented.

### 9.5 Document Authorization
- PostgreSQL stores document access permissions.
- FastAPI checks permissions before retrieval.
- ChromaDB searches are filtered to authorized documents.
- Unauthorized requests return appropriate errors.

### 9.6 Security
- Password hashing and verification.
- JWT signature and expiry validation.
- Backend role and document permission checks.
- Secure secret management.
- Login rate limiting.
- Audit logging for sensitive admin operations.



## 10. Safety Guardrails and PII Protection

### 10.1 Input Validation
- Validate user questions and API request payloads.
- Restrict file types and upload sizes.
- Validate document content and reject unsupported files.
- Apply request and resource limits.

### 10.2 PII Detection and Masking
- Detect sensitive personal information during ingestion.
- Mask detected PII before embedding generation.
- Protect original documents in restricted storage.
- Minimize sensitive information sent to external LLMs.
- Test detection accuracy and handle missed PII risks.

### 10.3 Prompt Injection Protection
- Treat uploaded documents and web results as untrusted data.
- Separate system instructions from retrieved content.
- Prevent retrieved content from overriding permissions.
- Restrict tool execution through backend authorization.
- Validate external tool arguments and results.

### 10.4 Access Control
- Enforce Admin and User permissions on backend APIs.
- Check document-level permissions before retrieval.
- Prevent unauthorized access to chat history and documents.

### 10.5 Output Safety
- Check responses for unauthorized sensitive information.
- Include source references when available.
- Avoid unsupported claims and fabricated citations.
- Return safe errors without exposing secrets.

### 10.6 Monitoring
- Log security-relevant events.
- Monitor failed login and unauthorized access attempts.
- Avoid logging passwords, tokens, or raw sensitive data.



## 11. Context Window and Token Management

### 11.1 Token Budget
- Track input and output token consumption.
- Reserve tokens for final answer generation.
- Set model-specific context and response limits.
- Monitor token usage across agent calls.

### 11.2 Context Optimization
- Retrieve only relevant document chunks.
- Limit the number and size of retrieved results.
- Trim or summarize older chat history.
- Avoid sending unnecessary data to LLMs.
- Apply limits on tool calls and research iterations.

## 12. LLM and Web Search Fallback

### 12.1 Primary LLM
- Google Gemini is the primary language model.

### 12.2 Secondary LLM
- Configure a compatible secondary LLM provider.
- Trigger fallback for supported temporary failures.
- Use bounded retries and timeouts.
- Validate tool-calling and output compatibility.
- Do not bypass authentication or security policies.

### 12.3 Web Search Fallback
- Tavily is the primary web search provider.
- Use a configured alternate provider when Tavily fails.
- Preserve source URLs and relevant metadata.
- Return a controlled error if no provider succeeds.

## 13. Error Handling and Observability

### 13.1 Error Handling
- Validate API requests and uploaded files.
- Handle authentication and authorization failures.
- Handle database, parser, LLM, and tool errors.
- Use bounded retries for transient failures.
- Return clear error messages without exposing secrets.

### 13.2 Logging and Monitoring
- Record request IDs and processing duration.
- Track LLM calls, token usage, and fallback events.
- Log document processing failures.
- Monitor tool failures and unauthorized access.
- Avoid logging credentials or sensitive document data.

### 13.3 Reliability
- Prevent uncontrolled agent loops.
- Apply API timeouts and rate limits.
- Gracefully handle unavailable external services.
- Never fabricate answers when evidence is missing.


## 14. MCP Tool Integration

### 14.1 Overview
The application supports approved external tools through
the Model Context Protocol (MCP).

### 14.2 Architecture
- LangGraph agents request tool execution.
- An MCP client communicates with configured MCP servers.
- MCP servers expose approved tools and resources.
- Backend authorization controls tool access.
- Tool results are treated as untrusted external data.

### 14.3 Security
- Allowlist approved MCP servers and tools.
- Validate tool arguments and responses.
- Restrict access based on user permissions.
- Protect credentials and sensitive information.
- Log tool execution metadata and errors.
- Require approval for sensitive operations.

## 15. React Frontend Architecture

### 15.1 Technology
- React.js
- JavaScript
- CSS
- FastAPI REST API integration

### 15.2 Application Screens

Login Page:
- Email and password login.
- Authentication error handling.

Admin Dashboard:
- Create and delete users.
- Upload and manage documents.
- Assign document access permissions.
- View document processing status.

User Dashboard:
- Submit research questions.
- Display AI-generated answers.
- Show document and web source references.
- View persistent chat history.

### 15.3 Frontend Structure
- Reusable UI components.
- Page-level components.
- API service layer.
- Authentication state management.
- Protected routes based on roles.
- Loading and error states.

### 15.4 Security
- Do not expose API keys in frontend code.
- Enforce authorization on the backend.
- Use secure authentication handling.
- Sanitize or safely render untrusted content.

## 16. Implementation Strategy

- Preserve the existing working FastAPI application.
- Introduce new backend modules incrementally.
- Build and test authentication and database integration.
- Implement document ingestion and RAG.
- Extend LangGraph with specialized agents.
- Integrate approved MCP tools.
- Add fallback, guardrails, and token management.
- Migrate the existing frontend to React.
- Perform end-to-end testing and documentation.
