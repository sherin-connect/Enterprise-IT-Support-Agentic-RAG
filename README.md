**# 🧠 Enterprise IT Support Agentic RAG&#x20;**



**### An Enterprise-Ready Agentic RAG System for Intelligent IT Support**



The ****Enterprise IT Support Agentic RAG ** is an end-to-end **Forward Deployed Engineer (FDE) project** that transforms a notebook-based Agentic RAG workflow into a deployable internal IT support product.**



The system combines ****LangGraph, FastAPI, Pinecone, Groq, Tavily, and a lightweight web interface**** to create an intelligent IT support assistant capable of retrieving information from private company knowledge, evaluating the quality of that information, and intelligently switching to external sources when necessary.



Rather than simply retrieving documents and generating an answer, the system makes decisions about ****where to search, whether the retrieved evidence is trustworthy, when to retry, and how to respond****.



---



**# 🎯 1. Business Problem**



**## Customer**



****Northstar Solutions**** — a fictional enterprise with approximately ****3,000 employees****.



**## The Challenge**



Northstar Solutions's internal IT team maintains a large collection of documentation, including:



* VPN setup instructions

* Password and MFA policies

* Software installation procedures

* Laptop troubleshooting guides

* IT policies

* Service-desk runbooks

* Internal support documentation



Despite having this knowledge available, employees continue to create repetitive support tickets because finding the right information is often difficult.



Common problems include:



* Employees don't know where the correct document is located.

* Traditional keyword search produces too many irrelevant results.

* Conventional chatbots can generate unsupported or hallucinated answers.

* Internal documentation may be incomplete or outdated.

* Some questions require up-to-date information that only exists on the public web.



The result is increased workload for IT support teams and unnecessary delays for employees.



---



**## 💡 Example Scenario**



An employee asks:



> ****"I cannot connect to the company VPN. How should I troubleshoot it?"****



This information should come from the company's internal knowledge base.



The system should therefore:



```text

User Question

     ↓

Private Knowledge Base

     ↓

Retrieve Company Documentation

     ↓

Evaluate Evidence

     ↓

Generate Grounded Answer

```



There is no reason to search the public internet.



---



Now consider:



> ****"What does Microsoft documentation recommend for backing up BitLocker recovery keys?"****



The internal knowledge base may not contain current outage information.



Instead of guessing, the system should recognize that the private evidence is insufficient and intelligently switch to an external search:



```text

Private KB Search

       ↓

Evidence is Weak

       ↓

External Web Search

       ↓

Evaluate Web Evidence

       ↓

Generate Answer

       ↓

Show External-Source Warning

```



This source-selection capability is one of the core ideas behind the project.



---



**## Demo Knowledge Base

The `data/sample_kb/` directory contains four synthetic Markdown documents for the fictional company **Northstar Solutions**. These are demonstration data, not policies from a real organization.

| Document | Coverage |
|---|---|
| `company_it_handbook.md` | IT support channels, incident priorities, password and MFA rules, VPN access, device usage, data handling, onboarding and offboarding |
| `service_desk_runbook.md` | VPN troubleshooting, account lockout, slow computers, phishing reports, software installation, escalation and ticket closure |
| `endpoint_security_policy.md` | BitLocker encryption, recovery-key storage, endpoint protection, firewall, updates and lost devices |
| `access_and_onboarding_guide.md` | Application access, shared-drive permissions, new employee setup, role changes, departures and access reviews |

The company name and policy details are fictional. Do not present these documents as real customer policies. For a real deployment, replace them with approved organizational documentation and apply the organization's access-control and data-handling requirements.

---

# 🎯 2. Business Goals**



The objective is to build a secure and practical ****IT Support Copilot**** that can:



1\. Search trusted private company knowledge first.

2\. Evaluate whether retrieved evidence is sufficient.

3\. Use external web search only when necessary.

4\. Rewrite weak queries and retry retrieval.

5\. Generate answers grounded in retrieved evidence.

6\. Expose the decision path for transparency and debugging.

7\. Allow authorized administrators to add new company documents.

8\. Provide a deployable API and user interface rather than a notebook-only prototype.



---



**# 🧑‍💻 3. Why This Is an FDE Project**



A Forward Deployed Engineer does more than build an LLM demo.



The goal is to take a ****real customer problem**** and turn it into a usable, maintainable product.



This project demonstrates the complete progression:



```text

Customer Problem

       ↓

Discovery & Requirements

       ↓

Solution Architecture

       ↓

Knowledge / Data Integration

       ↓

Agentic RAG Development

       ↓

API Development

       ↓

User Interface

       ↓

Security & Access Control

       ↓

Audit & Observability

       ↓

Testing

       ↓

Deployment

       ↓

Monitor → Improve → Iterate

```



The repository is structured to demonstrate each stage of this process.



---



**# 🏗️ 4. System Architecture**



```text

                    ┌─────────────────────┐

                    │   Employee / User   │

                    └──────────┬──────────┘

                               │

                               ▼

                    ┌─────────────────────┐

                    │ HTML / CSS / JS     │

                    │      Web UI         │

                    └──────────┬──────────┘

                               │

                         POST /api/chat

                               │

                               ▼

                    ┌─────────────────────┐

                    │       FastAPI       │

                    │       Backend       │

                    └──────────┬──────────┘

                               │

                               ▼

                    ┌─────────────────────┐

                    │     LangGraph       │

                    │ Agentic RAG Engine  │

                    └──────────┬──────────┘

                               │

                 ┌─────────────┴─────────────┐

                 │                           │

                 ▼                           ▼

        ┌─────────────────┐         ┌─────────────────┐

        │   Private KB    │         │   Tavily Web    │

        │     Pinecone    │         │     Search      │

        └────────┬────────┘         └────────┬────────┘

                 │                           │

                 └─────────────┬─────────────┘

                               │

                               ▼

                    ┌─────────────────────┐

                    │      Groq LLM       │

                    │ Grounded Generation │

                    └─────────────────────┘

```



---



**# 🤖 5. Agentic RAG Workflow**



The system follows a stateful, decision-driven workflow implemented with ****LangGraph****.



```text

                         User Question

                              │

                              ▼

                     ┌────────────────┐

                     │ 1. Route Query │

                     └───────┬────────┘

                             │

               ┌─────────────┴─────────────┐

               │                           │

               ▼                           ▼

        Greeting / Chat             IT Support Query

               │                           │

               ▼                           ▼

        Direct Response          Private KB Retrieval

                                           │

                                           ▼

                                Grade Private Evidence

                                           │

                              ┌────────────┴────────────┐

                              │                         │

                            GOOD                      WEAK

                              │                         │

                              ▼                         ▼

                       Generate Answer           Tavily Web Search

                                                        │

                                                        ▼

                                             Grade Web Evidence

                                                        │

                                          ┌─────────────┴─────────────┐

                                          │                           │

                                        GOOD                        WEAK

                                          │                           │

                                          ▼                           ▼

                                  Generate Answer              Rewrite Query

                                                                      │

                                                                      ▼

                                                               Retry Retrieval

                                                                      │

                                                                      ▼

                                                              Retry Limit?

                                                                      │

                                                                      ▼

                                                         Insufficient Evidence

```



---



**# 🧠 6. Why Agentic RAG?**



A traditional RAG pipeline typically follows a simple pattern:



```text

Question

   ↓

Retrieve Documents

   ↓

Generate Answer

```



While this works for straightforward use cases, it doesn't provide much control over what happens when retrieval fails.



This project introduces decision-making into the workflow:



```text

Question

   ↓

Route

   ↓

Retrieve

   ↓

Evaluate Evidence

   ↓

Choose Knowledge Source

   ↓

Rewrite Query if Necessary

   ↓

Retry

   ↓

Generate Grounded Answer

```



The system can therefore adapt its behavior based on the current state of the workflow.



This allows it to answer from trusted internal knowledge when possible, use external sources when necessary, and avoid blindly generating answers from weak evidence.



---



**# 🛠️ 7. Technology Stack**



| Layer               | Technology                  | Role                                                       |

| ------------------- | --------------------------- | ---------------------------------------------------------- |

| Agent Orchestration | ****LangGraph****               | Stateful workflow and conditional routing                  |

| LLM                 | ****Groq****                    | Query routing, evidence grading, rewriting, and generation |

| Embeddings          | ****HuggingFace / OpenAI****    | Document and query vectorization                           |

| Vector Database     | ****Pinecone****                | Private enterprise knowledge retrieval                     |

| Web Search          | ****Tavily****                  | External information retrieval                             |

| Backend             | ****FastAPI****                 | REST API and application backend                           |

| Frontend            | ****HTML / CSS / JavaScript**** | Employee-facing interface                                  |

| Audit Logging       | ****SQLite****                  | Decision-path and query logging                            |

| Document Processing | ****PDF / TXT / MD / DOCX****   | Enterprise knowledge ingestion                             |

| Deployment          | ****Docker****                  | Reproducible application deployment                        |



---



**# 📂 8. Project Structure**



```text

FDE_Agentic_RAG_IT_Copilot/

│

├── app/

│   │

│   ├── api/

│   │   └── routes.py

│   │       # Chat, health-check, and ingestion endpoints

│   │

│   ├── core/

│   │   ├── config.py

│   │   │   # Environment configuration

│   │   └── logging.py

│   │       # Application logging

│   │

│   ├── rag/

│   │   ├── state.py

│   │   │   # LangGraph state and structured decisions

│   │   ├── vectorstore.py

│   │   │   # Pinecone and embedding integration

│   │   └── workflow\.py

│   │       # Complete Agentic RAG workflow

│   │

│   ├── services/

│   │   ├── audit.py

│   │   │   # SQLite audit logging

│   │   └── ingestion.py

│   │       # Document loading and chunking

│   │

│   └── main.py

│       # FastAPI application entry point

│

├── data/

│   └── sample_kb/

│       ├── company_it_handbook.md

│       └── service_desk_runbook.md

│

├── static/

│   ├── css/

│   │   └── style.css

│   └── js/

│       └── app.js

│

├── templates/

│   └── index.html

│

├── tests/

│   └── test_ingestion.py

│

├── uploads/

│

├── .env.example

├── Dockerfile

├── ingest_sample_kb.py

├── requirements.txt

├── run.py

└── README.md

```



---



**# ⚙️ 9. Setup**



**## Step 1 — Create a Virtual Environment**



```bash

python -m venv venv

```



**### Windows**



```bash

venv\Scripts\activate

```



**### macOS / Linux**



```bash

source venv/bin/activate

```



---



**## Step 2 — Install Dependencies**



```bash

pip install -r requirements.txt

```



---



**## Step 3 — Configure Environment Variables**



Create a `.env` file in the project root:



```env

# LLM API Keys

GROQ_API_KEY=your_groq_api_key_here

OPENAI_API_KEY=your_openai_api_key_here



# External Search

TAVILY_API_KEY=your_tavily_api_key_here



# Pinecone

PINECONE_API_KEY=your_pinecone_api_key_here

PINECONE_INDEX_NAME=fde-it-support-rag

PINECONE_NAMESPACE=company-it-kb



# Models

GROQ_MODEL=openai/gpt-oss-20b

OPENAI_MODEL=gpt-4o-mini

EMBEDDING_MODEL=text-embedding-3-small



# Security

ADMIN_API_KEY=change-me-in-production



# Application

APP_ENV=development

```



---



**## Environment Variable Reference**



| Variable              | Purpose                          | Required |

| --------------------- | -------------------------------- | -------- |

| `GROQ_API_KEY`        | Groq LLM access                  | ✅        |

| `OPENAI_API_KEY`      | OpenAI embeddings / fallback LLM | ✅        |

| `TAVILY_API_KEY`      | External web search              | ✅        |

| `PINECONE_API_KEY`    | Pinecone vector database         | ✅        |

| `PINECONE_INDEX_NAME` | Pinecone index                   | Optional |

| `PINECONE_NAMESPACE`  | Knowledge-base namespace         | Optional |

| `GROQ_MODEL`          | Groq model identifier            | Optional |

| `OPENAI_MODEL`        | OpenAI model identifier          | Optional |

| `EMBEDDING_MODEL`     | Embedding model                  | Optional |

| `ADMIN_API_KEY`       | Admin endpoint authentication    | Optional |

| `APP_ENV`             | Application environment          | Optional |



---



**## 🔐 Security Notes**



Never commit credentials to source control.



Make sure `.env` is included in `.gitignore`:



```gitignore

.env

venv/

__pycache__/

```



For production deployments:



* Use strong randomly generated secrets.

* Rotate API keys regularly.

* Restrict administrative endpoints.

* Store secrets using a dedicated secret-management system.

* Never hardcode credentials in application code.



---



**# 📚 10. Ingest the Knowledge Base**



Place the four Markdown files in `data/sample_kb/` before running ingestion. The expected directory is:

```text
data/
└── sample_kb/
    ├── company_it_handbook.md
    ├── service_desk_runbook.md
    ├── endpoint_security_policy.md
    └── access_and_onboarding_guide.md
```

Load the sample company documentation into Pinecone:



```bash

python ingest_sample_kb.py

```



The ingestion pipeline follows:



```text

Company Documents

       ↓

Document Loader

       ↓

Text Extraction

       ↓

Recursive Chunking

       ↓

Embeddings

       ↓

Pinecone

       ↓

Private Knowledge Base

```



Supported document formats include:



* `.pdf`

* `.txt`

* `.md`

* `.docx`



---



**# ▶️ 11. Run the Application**



Start the application:



```bash

python run.py

```



Open the web interface:



```text

http\://127.0.0.1:8000

```



FastAPI interactive documentation is available at:



```text

http\://127.0.0.1:8000/docs

```



---



**# 🧪 12. Demo Scenarios**



The following questions are aligned with the supplied Northstar Solutions sample documents:

| Demo question | Expected behavior |
|---|---|
| What is the VPN portal address? | Private knowledge base |
| What is the initial response target for a P1 incident? | Private knowledge base |
| How should I troubleshoot VPN connectivity? | Private knowledge base |
| Where must BitLocker recovery keys be stored? | Private knowledge base |
| How do I request shared-drive access? | Private knowledge base |
| What should I do after an unexpected MFA prompt? | Private knowledge base |
| What is Northstar's annual bonus percentage? | State that the internal KB does not contain this information |
| What does Microsoft documentation recommend for backing up BitLocker recovery keys? | Potential external web-search fallback |

For unsupported HR questions, the assistant should not invent an answer. External search is appropriate for public-information questions, but external results must not be represented as Northstar company policy.

The project includes several scenarios that demonstrate different branches of the Agentic RAG workflow.



---



**## Demo A — Private Knowledge Base**



**### Question**



> ****I cannot connect to the company VPN. How should I troubleshoot it?****



**### Expected Workflow**



```text

Router

  ↓

Private KB

  ↓

Retrieve Documents

  ↓

Evidence Grade → GOOD

  ↓

Generate from Private KB

```



**### Key Concept**



The system prioritizes trusted internal documentation instead of unnecessarily searching the public internet.



---



**# Demo B — Company Security Policy**



**### Question**



> ****Can IT support ask me to share my MFA code?****



The company handbook contains the relevant policy stating that employees must never share passwords or MFA codes with support personnel.



**### Expected Workflow**



```text

Router

  ↓

Private KB

  ↓

Retrieve Policy

  ↓

Evidence Grade → GOOD

  ↓

Generate Private KB Answer

```



**### Key Concept**



RAG allows the model to answer questions using ****company-specific knowledge that was not part of its original training data****.



---



**# Demo C — Current External Information**



**### Question**



> ****What does Microsoft documentation recommend for backing up BitLocker recovery keys?****



If the internal knowledge base does not contain sufficient information, the system can fall back to external search.



**### Expected Workflow**



```text

Router

  ↓

Private KB

  ↓

Evidence Grade → WEAK

  ↓

Tavily Web Search

  ↓

Web Evidence Grade → GOOD

  ↓

Generate Web-Based Answer

```



**### Key Concept**



The system can dynamically select between ****private enterprise knowledge and external information**** rather than relying on a single retrieval source.



---



**# Demo D — Query Rewriting**



**### Question**



> ****My work communication app is acting strange after the new update. What should I do?****



If the initial retrieval results are insufficient, the system can rewrite the query and retry the search.



**### Workflow**



```text

Initial Query

     ↓

Private KB

     ↓

Weak Evidence

     ↓

External Search

     ↓

Weak Evidence

     ↓

Query Rewriting

     ↓

Retry Retrieval

```



A retry guard prevents the workflow from entering an infinite loop.



**### Key Concept**



Retrieval failure doesn't necessarily mean the workflow has failed.



An agent can improve the query, try again, and stop once a defined retry limit has been reached.



---



**# Demo E — Simple Conversation**



**### Question**



> ****Hello!****



**### Expected Workflow**



```text

Router

  ↓

DIRECT

  ↓

Direct Response

```



**### Key Concept**



Not every interaction requires vector retrieval or web search.



Simple conversational messages can bypass the expensive RAG pipeline entirely.



---



**# 📤 13. Document Upload**



The application includes an ****Add Company Document**** interface for authorized users.



Administrators can upload:



* PDF

* TXT

* Markdown

* DOCX



The ingestion pipeline automatically processes the document:



```text

Upload

   ↓

Validate File Type

   ↓

Extract Text

   ↓

Recursive Chunking

   ↓

Generate Embeddings

   ↓

Index in Pinecone

   ↓

Available for Retrieval

```



This allows the knowledge base to evolve without requiring developers to modify application code whenever a new company policy or support document is published.



---



**# 🔌 14. API**



**## `GET /api/health`**



Returns the application's health status.



---



**## `POST /api/chat`**



Submit an IT support question.



**### Request**



```json

{

  "question": "How do I reset my company password?"

}

```



**### Example Response**



```json

{

  "answer": "...",

  "source_used": "private_kb",

  "trace": [

    "Router → KB",

    "Private KB retrieval → 4 chunks",

    "KB evidence grade → GOOD",

    "Answer generation → PRIVATE KB"

  ],

  "citations": []

}

```



The response exposes both the generated answer and the workflow trace, making the system easier to understand, debug, and demonstrate.



---



**## `POST /api/ingest`**



Uploads a new company document and adds its content to the Pinecone knowledge base.



This endpoint is protected using the `X-Admin-Key` request header.



---



**# 🔍 15. Key Engineering Concepts Demonstrated**



This project goes beyond a basic chatbot and demonstrates several important production-oriented AI engineering concepts:



**### Agentic Workflows**



Using LangGraph to create stateful workflows with conditional routing and controlled execution.



**### Retrieval-Augmented Generation**



Grounding LLM responses in external enterprise knowledge rather than relying solely on model knowledge.



**### Retrieval Evaluation**



Evaluating retrieved evidence before deciding whether it is suitable for answer generation.



**### Multi-Source Retrieval**



Combining private enterprise knowledge with public web search when appropriate.



**### Query Rewriting**



Automatically improving weak search queries and retrying retrieval.



**### Guardrails**



Using retry limits and evidence checks to reduce unreliable behavior and prevent workflow loops.



**### Observability**



Exposing the agent's decision path to make behavior easier to understand and debug.



**### Enterprise Knowledge Ingestion**



Allowing authorized users to continuously add and update company documentation.



**### API-First Architecture**



Separating the AI workflow from the presentation layer through a FastAPI backend.



---



**# 🚀 16. Future Improvements**



Potential extensions for the system include:



* 🔐 Enterprise authentication and SSO

* 👥 Role-based access control

* 📊 Advanced observability dashboards

* 📝 Better citation and source attribution

* 🔄 Automated document synchronization

* 🗂️ Department-level knowledge isolation

* 🧪 Evaluation datasets and automated RAG benchmarks

* 📈 Retrieval and answer-quality metrics

* 💬 Conversation history and user-specific context

* 🔔 Automated notifications for updated policies

* 🛡️ PII detection and sensitive-data protection

* ☁️ Cloud deployment

* ⚙️ Production-grade secret management

* 📚 Integration with enterprise systems such as SharePoint, Confluence, or internal ticketing platforms



---



**# 🤝 17. Contributing**



Contributions are welcome.



To contribute:



**### 1. Fork the repository**



**### 2. Create a feature branch**



```bash

git checkout -b feature/your-feature

```



**### 3. Make your changes**



**### 4. Commit your changes**



```bash

git commit -m "Add your feature"

```



**### 5. Push the branch**



```bash

git push origin feature/your-feature

```



**### 6. Open a Pull Request**



Please include a clear description of the problem being solved and the changes introduced.



---



**# 📄 18. License**



This project is open source.



Add an appropriate license, such as the ****MIT License****, before publishing the repository.



---



**# ⭐ 19. Project Summary**



****Enterprise IT Support Agentic RAG Copilot**** demonstrates how an LLM-powered notebook can evolve into a practical enterprise application.



Instead of building a chatbot that simply:



```text

Retrieve → Generate

```



the system introduces an intelligent decision layer:



```text

Understand

    ↓

Route

    ↓

Retrieve

    ↓

Evaluate

    ↓

Choose Source

    ↓

Rewrite / Retry

    ↓

Generate

    ↓

Audit

```



The result is a more controlled and transparent approach to enterprise AI—one that prioritizes trusted internal knowledge, uses external information when necessary, and exposes its reasoning path for debugging and evaluation.



> ****From a simple RAG prototype to a deployable, decision-driven enterprise AI copilot.****
