# ComplaintIQ - Enterprise Complaint Management System

An AI-powered complaint management system with hybrid decision engine (policy rules + ML classification), fraud detection, SLA tracking, and a full admin dashboard.

## Architecture

```
Customer submits complaint
        │
        ▼
┌─────────────────┐
│  Policy Rules   │──→ Match? → Decision (refund/deny/escalate)
│  (JSON config)  │
└────────┬────────┘
         │ No match
         ▼
┌─────────────────┐
│   ML Classifier │──→ Prediction → Decision
│  (scikit-learn) │
└────────┬────────┘
         │ No model
         ▼
    Escalate (fallback)
```

Each complaint is also run through:
- **Intelligence layer** — severity detection, root cause analysis, multi-issue classification, sentiment analysis
- **Fraud detector** — pattern-based abuse scoring using customer history (SQLite)
- **SLA engine** — deadline calculation based on severity (critical: 30min, high: 2hr, medium: 8hr, low: 24hr)

## Features

### Core Intelligence
- Hybrid decision engine (policy rules → ML → escalation fallback)
- Severity detection (critical, high, medium, low)
- Multi-issue classification from free text
- Root cause analysis (restaurant, delivery, logistics, app, packaging, weather)
- Fraud/abuse pattern detection with risk scoring
- Explainable decisions with reasoning

### Customer Experience
- Complaint submission with templates for common issues
- Evidence file upload (images, PDFs)
- AI-powered complaint text rewriting
- Email notifications with HTML decision summaries

### Admin Dashboard
- Real-time stats and analytics
- Time-series charts (volume, decision, severity, fraud)
- Customer complaint history and risk profiles
- Batch CSV processing for bulk classification
- Role-based access control (admin, agent, viewer)
- SLA tracking with overdue alerts
- SMTP configuration and testing
- Audit log with CSV export

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run the application
python main.py
```

## URLs

| Endpoint | Description |
|----------|-------------|
| `http://localhost:8081` | Customer-facing home page |
| `http://localhost:8081/admin` | Admin dashboard |
| `http://localhost:8081/login` | Admin login |
| `POST /api/classify` | Complaint classification API |
| `POST /api/batch/classify` | Batch CSV processing |
| `GET /api/analytics/overview` | Dashboard analytics |
| `GET /health` | Health check |

## API Example

```bash
curl -X POST http://localhost:8081/api/classify \
  -H "Content-Type: application/json" \
  -d '{
    "order_id": "ORD-12345",
    "issue_type": "late_delivery",
    "complaint_text": "My food arrived 2 hours late and was cold",
    "email": "customer@example.com",
    "order_value": 25.99
  }'
```

**Response:**
```json
{
  "complaint_id": "A1B2C3D4E5F6",
  "decision": "refund",
  "confidence": 0.85,
  "source": "policy",
  "severity": "high",
  "sla_deadline": "2025-01-15T14:30:00",
  "categories": ["late_delivery", "damaged_item"],
  "fraud_risk": "low",
  "root_cause": "logistics_delay",
  "sentiment": "negative",
  "explanation": "This is a high severity complaint about late delivery, damaged item. The root cause appears to be logistics delay."
}
```

## Project Structure

```
├── main.py                     # Flask app (routes, API, middleware)
├── core/
│   ├── hybrid_engine.py        # Policy rules + ML decision engine
│   ├── intelligence.py         # Severity, root cause, sentiment analysis
│   ├── fraud_detector.py       # Customer abuse pattern detection
│   ├── customer_history.py     # Customer profile and history tracking
│   ├── audit.py                # SQLite audit log
│   └── mailer.py               # HTML email notifications
├── policies/
│   └── policy_rules_base.json  # Configurable policy rules
├── templates/
│   ├── index.html              # Customer-facing complaint form
│   ├── login.html              # Admin login
│   └── admin/                  # Dashboard, analytics, settings
├── static/
│   └── style.css               # Dark theme UI styles
├── requirements.txt
└── .env.example
```

## Tech Stack

- **Backend:** Python, Flask
- **ML:** scikit-learn, pandas, numpy
- **Database:** SQLite (audit log, customer history, fraud detection)
- **Email:** SMTP with HTML templates
- **Frontend:** Vanilla JS, Chart.js, CSS custom properties

## Demo Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |
| Agent | `agent` | `agent123` |
| Viewer | `viewer` | `viewer123` |

---
Built as a demonstration of hybrid AI decision systems for complaint management.
