# Knowledge Graph

DRAF graph entities:

- OEM
- Vehicle
- Battery
- Powertrain
- Range
- Charging System
- Payload
- Market Segment
- Use Case

Relationships:

- OEM owns Vehicle
- Vehicle uses Battery
- Vehicle uses Powertrain
- Vehicle uses Charging System
- Vehicle supports Use Case
- Vehicle belongs_to Market Segment
- Vehicle has Range/Payload
- Entities are sourced_from evidence URLs

The current graph service builds these relationships from validated product records.
