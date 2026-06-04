# Demo Walkthrough

## Demo Queries

- Tell me everything about Tata Signa 5530.S
- Compare Volvo FM Electric and Scania 45R Electric
- Show all electric trucks offered by Tata Motors
- Show all electric trucks offered by Volvo
- Show all products offered by Scania
- What are the key specifications of Volvo FM Electric?
- Compare Tata electric trucks with Volvo electric trucks

## Expected Behavior

The terminal streams classification, planning, discovery, reading, extraction, validation, trust scoring, and report generation logs. The workflow panel advances in real time. The final report includes official citations and a trust score.

## Judge Checklist

- Uses official sources only.
- Unsupported facts are marked `REJECT`.
- Reports contain citations.
- Frontend is connected to FastAPI and uses backend-generated reports.
- Backend can run without OpenAI through deterministic fallback.
