# ASB Document Automation System

> **AI-Powered Construction Document Generation Platform**  
> Automated generation of Method Statements, NCRs, and RFIs using OCR and LLM technologies

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-14+-black.svg)](https://nextjs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Component Diagram](#component-diagram)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Development](#development)

---

## 🎯 Overview

ASB Document Automation is an enterprise-grade system that leverages AI to automate the generation of critical construction documents. The system processes Bill of Quantities (BOQ), Project Details, and Work Inspection Reports (WIR) to generate professional documentation including:

- **Method Statements** - Comprehensive work procedure documentation
- **NCR (Non-Conformance Reports)** - Quality control and issue tracking
- **RFI (Request for Information)** - Project query management

The system follows **Clean Architecture** principles, implementing SOLID design patterns for maintainability, scalability, and testability.

---

## 🏗️ Architecture

The system implements a **Clean Architecture** pattern with clear separation of concerns across layers:

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[Next.js UI<br/>React Components]
        Store[Zustand State<br/>Management]
    end
    
    subgraph "Presentation Layer"
        API[FastAPI REST API<br/>Routes & Controllers]
        MW[Middleware<br/>CORS, Logging]
    end
    
    subgraph "Application Layer"
        DPS[Document Processing<br/>Service]
        WF[Workflow<br/>Orchestration]
    end
    
    subgraph "Domain Layer"
        GEN[Document Generators<br/>Method Statement/NCR/RFI]
        PARSE[Parsers<br/>BOQ/Project Details]
    end
    
    subgraph "Infrastructure Layer"
        OCR[OCR Service<br/>Google Vision API]
        LLM[LLM Service<br/>Groq/AI Models]
        DB[(SQLite Storage<br/>Workflow State)]
        FS[File System<br/>Document Storage]
    end
    
    subgraph "External Services"
        GAPI[Google Cloud<br/>Vision API]
        GROQ[Groq API<br/>LLM Provider]
    end
    
    UI --> API
    Store --> UI
    API --> MW
    MW --> DPS
    DPS --> WF
    WF --> GEN
    WF --> PARSE
    GEN --> OCR
    GEN --> LLM
    DPS --> DB
    DPS --> FS
    OCR --> GAPI
    LLM --> GROQ
    
    classDef frontend fill:#61dafb,stroke:#000,stroke-width:2px,color:#000
    classDef presentation fill:#009688,stroke:#000,stroke-width:2px,color:#fff
    classDef application fill:#ff9800,stroke:#000,stroke-width:2px,color:#000
    classDef domain fill:#9c27b0,stroke:#000,stroke-width:2px,color:#fff
    classDef infrastructure fill:#f44336,stroke:#000,stroke-width:2px,color:#fff
    classDef external fill:#607d8b,stroke:#000,stroke-width:2px,color:#fff
    
    class UI,Store frontend
    class API,MW presentation
    class DPS,WF application
    class GEN,PARSE domain
    class OCR,LLM,DB,FS infrastructure
    class GAPI,GROQ external
```

### Architecture Layers

1. **Frontend Layer** - Next.js 14 with TypeScript, Tailwind CSS, and Zustand state management
2. **Presentation Layer** - FastAPI REST API with route handlers and middleware
3. **Application Layer** - Business logic orchestration and workflow management
4. **Domain Layer** - Core business entities, document generators, and parsers
5. **Infrastructure Layer** - External service integrations (OCR, LLM, Storage)

---

## 🧩 Component Diagram

This horizontal diagram shows the complete data flow from user interaction to document generation:

```mermaid
graph LR
    subgraph Client["🖥️ CLIENT"]
        USER[User<br/>Interface]
    end
    
    subgraph Frontend["⚛️ FRONTEND<br/>Next.js"]
        PAGES[Pages<br/>Generate/History]
        COMP[Components<br/>FileUpload/Progress]
        API_CLIENT[API Client<br/>Axios]
        STORE[State Store<br/>Zustand]
    end
    
    subgraph API["🔌 API LAYER<br/>FastAPI"]
        ROUTES[Routes<br/>Pipeline/Documents]
        APP[Application<br/>Factory]
    end
    
    subgraph Service["⚙️ SERVICE LAYER"]
        PROCESSOR[Document<br/>Processor]
        CONTAINER[Dependency<br/>Container]
    end
    
    subgraph Domain["📋 DOMAIN LOGIC"]
        PARSERS[Parsers<br/>BOQ/Project]
        GENERATORS[Generators<br/>MS/NCR/RFI]
    end
    
    subgraph Infra["🏢 INFRASTRUCTURE"]
        OCR_SVC[OCR Service<br/>Google Vision]
        LLM_SVC[LLM Service<br/>Groq Client]
        STORAGE[Storage<br/>SQLite]
        CACHE[Cache Layer<br/>File Hash]
    end
    
    subgraph External["☁️ EXTERNAL APIs"]
        GOOGLE[Google Cloud<br/>Vision API]
        GROQ_API[Groq<br/>LLM API]
    end
    
    subgraph FileSystem["💾 FILE SYSTEM"]
        INPUT[Input Files<br/>BOQ/WIR/Project]
        OUTPUT[Output Docs<br/>DOCX Files]
        TEMPLATES[Templates<br/>.docx]
    end
    
    USER -->|Upload Files| PAGES
    PAGES --> COMP
    COMP --> API_CLIENT
    API_CLIENT --> STORE
    API_CLIENT -->|HTTP POST| ROUTES
    ROUTES --> APP
    APP --> PROCESSOR
    PROCESSOR --> CONTAINER
    CONTAINER --> PARSERS
    CONTAINER --> GENERATORS
    PARSERS --> OCR_SVC
    GENERATORS --> LLM_SVC
    PROCESSOR --> STORAGE
    PROCESSOR --> CACHE
    OCR_SVC -->|API Call| GOOGLE
    LLM_SVC -->|API Call| GROQ_API
    PARSERS -->|Read| INPUT
    GENERATORS -->|Read| TEMPLATES
    GENERATORS -->|Write| OUTPUT
    OUTPUT -->|Download| API_CLIENT
    API_CLIENT -->|Display| USER
    
    classDef clientStyle fill:#e1f5ff,stroke:#01579b,stroke-width:3px,color:#000
    classDef frontendStyle fill:#b2dfdb,stroke:#00695c,stroke-width:3px,color:#000
    classDef apiStyle fill:#fff9c4,stroke:#f57f17,stroke-width:3px,color:#000
    classDef serviceStyle fill:#ffccbc,stroke:#bf360c,stroke-width:3px,color:#000
    classDef domainStyle fill:#e1bee7,stroke:#4a148c,stroke-width:3px,color:#000
    classDef infraStyle fill:#ffcdd2,stroke:#b71c1c,stroke-width:3px,color:#000
    classDef externalStyle fill:#cfd8dc,stroke:#37474f,stroke-width:3px,color:#000
    classDef fsStyle fill:#dcedc8,stroke:#33691e,stroke-width:3px,color:#000
    
    class USER clientStyle
    class PAGES,COMP,API_CLIENT,STORE frontendStyle
    class ROUTES,APP apiStyle
    class PROCESSOR,CONTAINER serviceStyle
    class PARSERS,GENERATORS domainStyle
    class OCR_SVC,LLM_SVC,STORAGE,CACHE infraStyle
    class GOOGLE,GROQ_API externalStyle
    class INPUT,OUTPUT,TEMPLATES fsStyle
```

### Component Flow Description

1. **User Upload** → User uploads BOQ, Project Details, and WIR images via Next.js UI
2. **API Request** → Frontend sends multipart/form-data to FastAPI backend
3. **Processing** → Document Processor orchestrates the workflow:
   - Parsers extract data from BOQ and Project Details
   - OCR Service extracts text from WIR images using Google Vision
   - Cache Layer prevents duplicate OCR processing using file hashing
4. **Generation** → Document Generators use LLM (Groq) to create documents:
   - Method Statement Generator
   - NCR Generator
   - RFI Generator
5. **Storage** → Generated documents saved to file system
6. **Response** → Document metadata and download links returned to frontend

---

## ✨ Features

### Core Functionality
- 📄 **Automated Document Generation** - Generate Method Statements, NCRs, and RFIs
- 👁️ **OCR Processing** - Extract text from WIR images using Google Cloud Vision
- 🤖 **AI-Powered Content** - Use Groq LLM for intelligent document generation
- 💾 **Smart Caching** - File hash-based caching to prevent duplicate processing
- 📊 **Progress Tracking** - Real-time pipeline status updates
- 📜 **Document History** - Track all generated documents with metadata
- 🔄 **Batch Processing** - Process multiple documents simultaneously

### Technical Features
- 🎯 **Clean Architecture** - Separation of concerns with SOLID principles
- 🔌 **Dependency Injection** - Loose coupling for testability
- 🛡️ **Error Handling** - Comprehensive exception handling and logging
- 📝 **Structured Logging** - JSON structured logs with contextual information
- 🔒 **Type Safety** - Pydantic models for data validation
- 🚀 **Async Operations** - Non-blocking I/O for better performance
- 🐳 **Docker Support** - Containerized deployment with docker-compose

---

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI 0.104+
- **Language**: Python 3.11+
- **OCR**: Google Cloud Vision API
- **LLM**: Groq API (Llama models)
- **Database**: SQLite
- **Document Processing**: python-docx, openpyxl
- **Async**: asyncio, tenacity (retry logic)
- **Logging**: structlog

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **HTTP Client**: Axios
- **UI Components**: Lucide React Icons, Framer Motion
- **Build Tool**: Turbopack

### DevOps
- **Containerization**: Docker, Docker Compose
- **Process Manager**: Uvicorn (ASGI server)
- **Environment**: dotenv configuration

---

## 🚀 Getting Started

### Prerequisites

```bash
# Required
- Python 3.11+
- Node.js 18+
- npm or yarn
- Google Cloud Vision API credentials
- Groq API key

# Optional
- Docker & Docker Compose
```

### Installation

#### Option 1: Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd asb_doc_automation
   ```

2. **Set up Python environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   # Copy example env file
   cp .env.example .env
   
   # Edit .env with your credentials
   GROQ_API_KEY=your_groq_api_key
   GOOGLE_APPLICATION_CREDENTIALS=path/to/google_credentials.json
   ```

4. **Set up Frontend**
   ```bash
   cd nextjs-frontend
   npm install
   ```

5. **Start the application**
   ```bash
   # From project root
   python main.py start
   ```

#### Option 2: Docker Deployment

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Access Points

- **Frontend UI**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **API Redoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/api/v1/health/ping

---

## 📁 Project Structure

```
asb_doc_automation/
├── main.py                      # Application entry point
├── docker-compose.yml           # Docker orchestration
├── requirements.txt             # Python dependencies
├── pyproject.toml              # Python project config
│
├── config/                      # Configuration layer
│   ├── settings.py             # Pydantic settings
│   ├── dependencies.py         # DI container
│   ├── exceptions.py           # Custom exceptions
│   ├── feature_flags.py        # Feature toggles
│   └── logging_config.py       # Logging setup
│
├── src/                         # Source code
│   ├── presentation/           # API layer
│   │   └── api/
│   │       ├── app.py         # FastAPI factory
│   │       └── routes/        # API endpoints
│   │           ├── health.py
│   │           ├── documents.py
│   │           ├── pipeline.py
│   │           └── frontend.py
│   │
│   ├── application/            # Business logic layer
│   │   └── process_documents.py  # Document processor service
│   │
│   ├── infrastructure/         # External services layer
│   │   ├── ocr/
│   │   │   ├── base.py        # OCR interface
│   │   │   └── google_vision.py  # Google Vision impl
│   │   ├── llm/
│   │   │   ├── base.py        # LLM interface
│   │   │   ├── cache.py       # LLM caching
│   │   │   └── groq_client.py # Groq implementation
│   │   ├── storage/
│   │   │   ├── base.py        # Storage interface
│   │   │   └── sqlite.py      # SQLite implementation
│   │   └── document_generators/
│   │       ├── base.py        # Generator interface
│   │       ├── method_statement.py
│   │       ├── ncr_generator.py
│   │       └── rfi_generator.py
│   │
│   ├── parsers/                # Document parsers
│   │   ├── boq_parser.py      # BOQ extraction
│   │   └── project_details_parser.py
│   │
│   └── generators/             # Legacy generators
│
├── nextjs-frontend/            # Next.js frontend
│   ├── src/
│   │   ├── app/               # App router pages
│   │   │   ├── page.tsx       # Dashboard
│   │   │   ├── generate/      # Document generation pages
│   │   │   └── history/       # Document history
│   │   ├── components/        # React components
│   │   ├── lib/               # Utilities
│   │   │   ├── api-client.ts  # API client
│   │   │   └── utils.ts
│   │   └── store/             # Zustand stores
│   └── package.json
│
├── templates/                  # Document templates (.docx)
├── input/                      # Input file storage
├── output/                     # Generated documents
├── logs/                       # Application logs
└── tests/                      # Test suites
    ├── unit/
    ├── integration/
    └── e2e/
```

---

## 📚 API Documentation

### Pipeline Endpoints

#### `POST /api/run-pipeline`
Start document generation pipeline

**Request:**
```typescript
Content-Type: multipart/form-data

{
  wir_images: File[],           // WIR inspection images
  boq_file?: File,              // Bill of Quantities
  project_details?: File,       // Project details document
  document_type: string         // "METHOD_STATEMENT" | "NCR" | "RFI"
}
```

**Response:**
```json
{
  "pipeline_id": "uuid",
  "status": "processing",
  "message": "Pipeline started successfully"
}
```

#### `GET /api/status/{pipeline_id}`
Get pipeline processing status

**Response:**
```json
{
  "pipeline_id": "uuid",
  "status": "completed",
  "progress": 100,
  "current_step": "generating_document",
  "generated_files": [
    {
      "type": "METHOD_STATEMENT",
      "filename": "Method_Statement_20231207.docx",
      "size": 45678
    }
  ]
}
```

#### `GET /api/download/{pipeline_id}/{doc_type}`
Download generated document

**Response:** Binary file stream (application/vnd.openxmlformats-officedocument.wordprocessingml.document)

### Health Endpoints

#### `GET /api/v1/health/ping`
Basic health check

#### `GET /api/v1/health/status`
Detailed system status including database connectivity

---

## 🔧 Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test suite
pytest tests/unit/
pytest tests/integration/
```

### Code Quality

```bash
# Format code
black src/

# Lint code
flake8 src/
pylint src/

# Type checking
mypy src/
```

### Frontend Development

```bash
cd nextjs-frontend

# Development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Lint
npm run lint
```

### Adding New Document Generator

1. Create new generator class in `src/infrastructure/document_generators/`
2. Implement `DocumentGenerator` interface
3. Define required fields and validation logic
4. Add template to `templates/` directory
5. Register in dependency container
6. Add route in `src/presentation/api/routes/`

Example:
```python
from .base import DocumentGenerator

class CustomGenerator(DocumentGenerator):
    async def generate(self, data, template_path, output_path):
        # Implementation
        pass
    
    def validate_data(self, data):
        # Validation logic
        pass
    
    def get_required_fields(self):
        return ["field1", "field2"]
```

---

## 📝 Environment Variables

```bash
# Application
APP_NAME=ASB Document Automation
APP_VERSION=0.1.0
ENVIRONMENT=development
DEBUG=false

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Frontend
FRONTEND_URL=http://localhost:3000
CORS_ORIGINS=["http://localhost:3000","http://localhost:8000"]

# Database
DATABASE_URL=sqlite:///./workflows.db

# File Storage
INPUT_DIR=./input
OUTPUT_DIR=./output
TEMPLATES_DIR=./templates
LOGS_DIR=./logs
MAX_FILE_SIZE_MB=50

# External Services
GROQ_API_KEY=your_groq_api_key
LLM_MODEL=llama-3.1-70b-versatile
GOOGLE_APPLICATION_CREDENTIALS=./google_cloud_credentials.json

# Logging
LOG_LEVEL=INFO
LOG_FILE=app.log
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- FastAPI for the excellent async web framework
- Next.js team for the React framework
- Google Cloud for Vision API
- Groq for LLM API access
- All open-source contributors

---

## 📞 Support

For issues, questions, or contributions, please open an issue in the GitHub repository.

**Built with ❤️ for the Construction Industry**
