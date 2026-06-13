# DRAF Demo Questions

Use `run-draf.bat`, then open `http://127.0.0.1:5173`.

## Current Capability Demo

- Tell me everything about Volvo FM Electric.
- Compare Volvo FM Electric and Scania 45R Electric.
- What are the key specifications of Tata Signa 5530.S?
- Recommend an electric truck for urban logistics operations and explain why.
- Show the source support for this answer.
- Analyze Ashok Leyland commercial vehicle portfolio.
- Analyze Daimler India Commercial Vehicles commercial vehicle portfolio.
- Generate a procurement recommendation for a fleet operator choosing between Volvo, Scania, Tata, Ashok Leyland, and Daimler India commercial vehicle platforms.

## Phase-3 Demo Additions

- Open `/admin/observability` to inspect registry counts, fact counts, image coverage, conflict counts, review counts, and ingestion job counts.
- Open `/admin/review-queue` to inspect low-confidence, inferred, conflict, or image review items.
- Open `/admin/ingestion-jobs` after running ingestion to confirm job records are persisted.
- Generate a portfolio and confirm the Sources section shows only Tier 1/Tier 2 evidence.
- Confirm unavailable cells use `Not Publicly Available`.
- Confirm the report includes a Confidence Summary.

## Portfolio Generator Demo

1. Enter an OEM name such as `Tata Motors Commercial Vehicles` or `Ashok Leyland`.
2. Click Generate Portfolio.
3. Confirm the right panel shows a grouped catalogue preview by category.
4. Use View or Download to open the generated DOCX.

Expected behavior:

- OEM name and document state stay fixed at the top of the Portfolio Generator.
- The grouped catalogue preview and DOCX column controls scroll below.
- Portfolio rows are grouped by category such as SCV, HCV, Bus, EV, or Other.
- Upcoming Models should contain only future vehicle/product candidates.
- Generic news, old launches, ARAI boilerplate, workshops, marketplace text, and source-site navigation should not appear as upcoming product details.
- When Groq is configured and live fetch is enabled, future product candidates are validated and cleaned before display.

## Diagnostics Demo

Use these backend endpoints to verify platform state:

```text
GET /admin/oem-coverage
GET /admin/discovery-status
GET /admin/retrieval-diagnostics?query=Analyze Ashok Leyland commercial vehicle portfolio.
POST /admin/run-ingestion?oem=Ashok Leyland
```

Expected current behavior:

- Volvo, Scania, and Tata answer from verified fallback seed knowledge.
- Ashok Leyland and Daimler India/BharatBenz answer from official evidence bootstrap sources.
- Other OEMs are configured with official crawl seeds and should appear in coverage/discovery dashboards.
- If an OEM lacks extracted product evidence, DRAF should show coverage status and retrieval diagnostics rather than silently substituting another OEM.

# DRAF Demo Question Bank

## ALTIGREEN

1. Analyze Altigreen's electric commercial vehicle portfolio and explain its positioning in the last-mile mobility market.

2. Which Altigreen vehicle would be most suitable for urban cargo delivery operations and why?

---

## ARRIVAL

1. Analyze Arrival's commercial EV strategy and how it differs from traditional OEM approaches.

2. Compare Arrival's vehicle philosophy with that of Tata Motors Commercial Vehicles.

---

## ASHOK LEYLAND LIMITED

1. What electric commercial vehicles does Ashok Leyland currently offer, and which fleet segments do they target?

2. Compare Ashok Leyland's electric vehicle strategy with Tata Motors Commercial Vehicles.

---

## ASHWA MOBILITY

1. Analyze Ashwa Mobility's product portfolio and identify its primary market focus.

2. Which Ashwa Mobility vehicle is best suited for intra-city logistics operations?

---

## ATUL AUTO

1. What electric mobility solutions does Atul Auto currently offer?

2. Analyze Atul Auto's role in urban and last-mile commercial transportation.

---

## BLUE ENERGY MOTORS

1. Analyze Blue Energy Motors' approach to sustainable commercial transportation.

2. Compare Blue Energy Motors' offerings with traditional diesel truck platforms.

---

## DAF TRUCKS

1. Analyze DAF Trucks' electrification strategy and commercial vehicle roadmap.

2. Compare DAF's electric truck portfolio with Volvo Trucks.

---

## DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD

1. What products does Daimler India Commercial Vehicles currently offer?

2. Compare Daimler India's commercial vehicle strategy with Tata Motors CV.

---

## EINRIDE

1. Analyze Einride's autonomous and electric freight transport strategy.

2. How does Einride's business model differ from conventional truck OEMs?

---

## EKA MOBILITY

1. Analyze EKA Mobility's commercial EV portfolio and target markets.

2. Compare EKA Mobility's product strategy with Ashok Leyland's electric initiatives.

---

## EULER MOTORS PVT LTD

1. What products does Euler Motors currently offer for cargo transportation?

2. Which Euler Motors vehicle is most suitable for urban delivery fleets?

---

## FORCE MOTORS LIMITED

1. Analyze Force Motors' commercial vehicle portfolio and electrification plans.

2. Compare Force Motors' offerings with SML Isuzu.

---

## GREENPOWER MOTOR

1. Analyze GreenPower Motor's electric vehicle portfolio.

2. Which GreenPower vehicles are best suited for fleet electrification projects?

---

## ISUZU INDIA

1. What commercial vehicles does Isuzu India currently offer?

2. Compare Isuzu India's product lineup with Force Motors.

---

## JBM AUTO LIMITED

1. Analyze JBM Auto's electric mobility strategy.

2. How is JBM Auto positioned within India's electric bus and commercial vehicle market?

---

## KINETIC GREEN

1. Analyze Kinetic Green's electric mobility offerings.

2. Which Kinetic Green products are most relevant for last-mile logistics operations?

---

## LION ELECTRIC

1. Analyze Lion Electric's strategy in the commercial EV market.

2. Compare Lion Electric's product portfolio with GreenPower Motor.

---

## MONTRA ELECTRIC

1. What electric commercial vehicles are offered by Montra Electric?

2. Analyze Montra Electric's role in fleet electrification.

---

## NIKOLA

1. Analyze Nikola's hydrogen and battery-electric truck strategy.

2. Compare Nikola's approach with Volvo Trucks' electrification roadmap.

---

## OLECTRA GREENTECH LIMITED

1. Analyze Olectra Greentech's commercial EV portfolio.

2. How does Olectra position itself in the public transportation market?

---

## OMEGA SEIKI MOBILITY

1. Analyze Omega Seiki Mobility's electric cargo vehicle portfolio.

2. Which Omega Seiki vehicle would best fit an urban delivery operation?

---

## PIAGGIO VEHICLES INDIA

1. Analyze Piaggio's electric commercial vehicle strategy.

2. Compare Piaggio's EV offerings with Kinetic Green.

---

## PROTERRA

1. Analyze Proterra's contribution to electric commercial transportation.

2. Compare Proterra's technology approach with Lion Electric.

---

## SCANIA INDIA

1. Analyze Scania India's electric truck strategy and current product offerings.

2. Compare Scania's electric vehicle portfolio with Volvo Trucks.

---

## SML ISUZU LIMITED

1. What products does SML Isuzu currently offer?

2. Compare SML Isuzu's commercial vehicle portfolio with Force Motors.

---

## STROM MOTORS

1. Analyze Strom Motors' mobility strategy and target customer segments.

2. How could Strom Motors contribute to urban transportation electrification?

---

## SWITCH MOBILITY LIMITED

1. Analyze Switch Mobility's electric vehicle strategy.

2. Compare Switch Mobility's approach with JBM Auto.

---

## TATA MOTORS LIMITED CV

1. Analyze Tata Motors Commercial Vehicles' electrification strategy across last-mile, urban, and regional transport segments.

2. Compare Tata Ace EV, Tata Ultra E.12, and Tata Prima E.55S for different logistics use cases.

---

## VAYVE MOBILITY

1. Analyze Vayve Mobility's product strategy and market positioning.

2. How does Vayve Mobility differentiate itself within the EV ecosystem?

---

## VE COMMERCIAL VEHICLES LIMITED

1. Analyze VE Commercial Vehicles' commercial vehicle portfolio.

2. Compare VE Commercial Vehicles' strategy with Daimler India Commercial Vehicles.

---

## VOLTA TRUCKS

1. Analyze Volta Trucks' urban freight electrification strategy.

2. Compare Volta Trucks' design philosophy with Volvo Trucks.

---

## VOLVO BUSES INDIA

1. Analyze Volvo Buses India's electric mobility strategy.

2. Compare Volvo's bus electrification efforts with its truck electrification efforts.

---

## WARDWIZARD INNOVATIONS

1. Analyze Wardwizard Innovations' role in India's EV ecosystem.

2. Which Wardwizard products are most relevant to commercial mobility applications?

---

## XOS TRUCKS

1. Analyze Xos Trucks' commercial EV strategy and target market.

2. Compare Xos Trucks' approach with Nikola's battery-electric vehicle strategy.

---

# Global Evaluator Questions

1. Compare the electric vehicle portfolios of Volvo, Scania, and Tata Motors Commercial Vehicles and recommend the best OEM for regional freight transport.

2. A logistics company plans to electrify its fleet over the next five years. Recommend the best vehicles for last-mile delivery, urban logistics, and regional freight transport using only verified OEM information.

3. Analyze how commercial vehicle OEMs are approaching electrification differently and identify the most scalable strategies for long-term fleet adoption.

4. Which OEM currently appears best positioned for commercial EV adoption in India, and why?

5. Generate a procurement recommendation for a fleet operator choosing between Volvo, Scania, Tata, Ashok Leyland, and Daimler India commercial vehicle platforms.
