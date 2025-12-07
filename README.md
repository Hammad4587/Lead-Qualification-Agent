# LeadForge - AI Lead Qualification & Enrichment System

LeadForge is an AI-powered lead qualification and enrichment system that uses Claude 3.5 Sonnet with LangGraph multi-agent orchestration to automatically research, score, and generate personalized outreach for B2B leads.

## Features

- **Multi-Agent AI System**: 4 specialized agents (Company Research, Personnel, Scoring, Outreach) working together via LangGraph
- **Lead Scoring**: AI-powered scoring (0-100) with detailed reasoning
- **Automatic Enrichment**: Company data, decision makers, tech stack, growth signals
- **Personalized Outreach**: AI-generated email templates and talking points
- **Dashboard**: Filter leads by score, industry, status, export to CSV
- **Mock Data**: Realistic test data without API rate limits

## Tech Stack

### Backend
- **FastAPI** - Async Python web framework
- **LangGraph** - Multi-agent orchestration
- **Claude 3.5 Sonnet** - LLM for enrichment and scoring
- **PostgreSQL** - Database
- **SQLAlchemy** - Async ORM
- **Alembic** - Database migrations

### Frontend
- **React 18 + TypeScript** - UI framework
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Lucide React** - Icons
- **React Router** - Navigation
- **Axios** - API client

## Architecture

### Multi-Agent Pipeline

```
START → Company Research → Personnel Research → Scoring → Outreach → END
```

**1. Company Agent**: Gathers company info (funding, headcount, tech stack, growth signals)
**2. Personnel Agent**: Identifies decision makers and contact strategy
**3. Scoring Agent**: Calculates lead score (0-100) with component scores and reasoning
**4. Outreach Agent**: Generates personalized email and talking points

### Database Schema

- **leads** - Core lead data
- **company_data** - Company enrichment
- **personnel** - Decision makers
- **lead_scores** - Scoring with reasoning
- **outreach_templates** - Email templates
- **enrichment_jobs** - Batch processing tracking
- **job_leads** - Job-to-lead associations

## Setup Instructions

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Anthropic API Key

### Backend Setup

1. **Create virtual environment**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create PostgreSQL database**
   ```bash
   createdb leadforge
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set:
   ```
   DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/leadforge
   ANTHROPIC_API_KEY=sk-ant-xxxxx
   ```

5. **Run migrations**
   ```bash
   alembic upgrade head
   ```

6. **Start backend server**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

   API will be available at `http://localhost:8000`
   Interactive docs: `http://localhost:8000/docs`

### Frontend Setup

1. **Install dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Configure environment**
   ```bash
   echo "VITE_API_URL=http://localhost:8000" > .env
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```

   Frontend will be available at `http://localhost:5173`

## Usage

### 1. Upload Leads

**CSV Upload:**
- Go to "Upload Leads" page
- Upload CSV with `company_name` column (optional: `domain`, `industry`)
- Enrichment automatically starts

**Manual Entry:**
- Fill out the manual entry form
- Click "Create Lead and Start Enrichment"

### 2. Monitor Enrichment

- Dashboard auto-refreshes to show enrichment status
- Status: `pending` → `processing` → `enriched` (or `failed`)
- View progress in real-time

### 3. View Lead Details

- Click on any lead in the dashboard
- See company info, decision makers, scoring, and outreach template
- All enrichment data displayed

### 4. Export Qualified Leads

- Apply filters (score, industry, status)
- Click "Export CSV"
- Download CSV with all enrichment data

## Sample CSV Format

```csv
company_name,domain,industry
Acme Corp,acme.com,SaaS
TechStart Inc,techstart.io,FinTech
```

## API Endpoints

### Leads
- `POST /api/leads/upload` - Upload CSV
- `POST /api/leads/manual` - Create single lead
- `GET /api/leads` - List leads (with filters)
- `GET /api/leads/{id}` - Get lead detail
- `DELETE /api/leads/{id}` - Delete lead
- `GET /api/leads/export/csv` - Export to CSV

### Enrichment
- `POST /api/enrichment/start` - Start enrichment job
- `GET /api/enrichment/jobs/{id}` - Get job status
- `GET /api/enrichment/jobs/{id}/leads` - Get job leads

## Project Structure

```
lead-forge/
├── backend/
│   ├── agents/               # LangGraph agents
│   │   ├── company_agent.py
│   │   ├── personnel_agent.py
│   │   ├── scoring_agent.py
│   │   ├── outreach_agent.py
│   │   └── orchestrator.py   # LangGraph workflow
│   ├── routes/               # FastAPI routes
│   │   ├── leads.py
│   │   └── enrichment.py
│   ├── services/             # Business logic
│   │   ├── lead_service.py
│   │   ├── enrichment_service.py
│   │   └── mock_data_service.py
│   ├── models.py             # SQLAlchemy models
│   ├── schemas.py            # Pydantic schemas
│   ├── config.py             # Configuration
│   ├── main.py               # FastAPI app
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/            # React pages
│   │   │   ├── LeadsDashboard.tsx
│   │   │   ├── LeadDetail.tsx
│   │   │   └── UploadLeads.tsx
│   │   ├── components/       # Reusable components
│   │   │   └── LeadScore.tsx
│   │   ├── services/
│   │   │   └── api.ts        # API client
│   │   ├── types/
│   │   │   └── index.ts      # TypeScript types
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

## Development Notes

### Mock Data Strategy

LeadForge uses deterministic mock data generators to simulate:
- Company information (funding, headcount, tech stack)
- Growth signals (hiring, recent funding, expansion)
- Decision makers with realistic titles

Same company always generates the same data (seeded by company name).

### LangGraph Workflow

The orchestrator chains 4 agents sequentially:
1. Each agent receives enriched state from previous agent
2. Agents add their data to the state
3. Errors are collected but don't stop workflow
4. Final state persisted to database

### Database Migrations

Create new migration after model changes:
```bash
cd backend
alembic revision --autogenerate -m "description"
alembic upgrade head
```

## Troubleshooting

### Database Connection Error
```bash
# Check PostgreSQL is running
brew services list  # macOS
sudo systemctl status postgresql  # Linux

# Verify connection
psql -U user -d leadforge
```

### Enrichment Fails
- Check `ANTHROPIC_API_KEY` is set correctly
- Verify API key has credits
- Check backend logs for errors

### Frontend Can't Connect
- Verify backend is running on port 8000
- Check CORS settings in `backend/main.py`
- Ensure `.env` has correct `VITE_API_URL`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: [Report bugs](https://github.com/yourusername/leadforge/issues)
- Documentation: See inline code comments and API docs at `/docs`
