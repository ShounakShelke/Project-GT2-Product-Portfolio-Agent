# vehicle_specification_sources.md

**Path:** `apps\backend\app\data\vehicle_specification_sources.md`

# Commercial Vehicle Specification Sources

## Overview
This document catalogs crucial commercial vehicle specifications that are widely published and accessible for virtually every commercial vehicle. These specifications are prominently listed on manufacturer websites, commercial automotive portals, and government transport databases.

## Source Categories

### 1. Manufacturer and Dealership Websites
Every major commercial vehicle manufacturer (such as Tata Motors, Ashok Leyland, or Mahindra) hosts exhaustive technical specifications for their product lineups.

**Key Information Available:**
- Look for the "Specifications", "Technical Specs", or "Brochure" links on individual vehicle pages
- These documents explicitly list:
  - Vehicle's GVW (Gross Vehicle Weight)
  - Payload capacity
  - Seating/passenger capacity
  - Engine specifications
  - Fuel type and efficiency
  - Suspension details

**Reference:** [1, 3, 7]

### 2. Commercial Vehicle Portals
Specialized B2B and automotive marketplaces aggregate detailed spec sheets for hundreds of commercial models to help buyers compare vehicles.

**Major Platforms:**
- MotorFloor
- TrucksBuses
- TruckDekho
- CardekhoTrucks
- 91Trucks
- Truck Junction

**Information Provided:**
- Payload capacity
- Passenger numbers
- Overall weight limits
- Price ranges
- Variant comparisons

**Reference:** [2, 7]

### 3. Government & Transport Authority Databases
Official governing bodies provide exact technical details to ensure safety and regulatory compliance.

**India-Specific Sources:**
- **Ministry of Road Transport and Highways (MoRTH):** https://morth.nic.in/
- **Vahan Portal:** https://vahan.parivahan.gov.in/vahan4dashboard/
  - Vehicle weight and passenger capacity data
  - Registration intelligence
  - Specific vehicle lookup capabilities
- **TransportBook Vahan Info Feature:** https://transportbook.in/features/vahan-info
- **ICAT (Indian Certificate of Automotive Research):** https://www.icat.in/
  - Vehicle certification and homologation context
- **ARAI (Automotive Research Association of India):** https://www.araiindia.com/
  - Automotive testing and certification context

**Reference:** [1, 4, 8, 9, 10]

## Key Specifications Explained

### Vehicle Weight Classifications
Understanding these definitions helps in interpreting product pages and specifications:

#### **GVW (Gross Vehicle Weight)**
- The maximum safe weight limit the manufacturer allows the fully loaded vehicle to reach
- Includes: empty vehicle, fluids, fuel, passengers, and cargo
- Critical for compliance and safety

#### **Unladen Weight (ULW) / Kerb Weight**
- The weight of the empty vehicle
- Excludes: cargo, passengers, and additional fluids (sometimes)
- Used as baseline for payload calculations

#### **Payload**
- The maximum allowable weight of the goods and passengers combined
- **Calculation:** Payload = GVW - ULW
- Critical for commercial operations and fleet planning

**Reference:** [2, 3, 7, 11]

## Vehicle Classification by GVW

| Classification | GVW Range | Examples | Use Cases |
|---|---|---|---|
| **SCV** (Small Commercial Vehicle) | < 3.5 tonnes | Pickup trucks, Mini trucks | Last-mile delivery, urban logistics |
| **LCV** (Light Commercial Vehicle) | 3.5-7.5 tonnes | Delivery vans, Light trucks | Regional transport, small fleet logistics |
| **ICV** (Intermediate Commercial Vehicle) | 7.5-12 tonnes | Cargo trucks, Flatbeds | General freight transport |
| **MCV** (Medium Commercial Vehicle) | 12-16 tonnes | Tippers, Mixers, Dump trucks | Construction, specialized transport |
| **HCV** (Heavy Commercial Vehicle) | ≥ 16 tonnes | Tractor-trailers, Prime movers | Long-haul, high-volume transport |
| **Bus** | Variable | Coaches, Minibuses | Passenger transport |
| **EV** (Electric Vehicle) | Variable | Battery-electric trucks | Zero-emission logistics |

## Regulatory Compliance Sources

### India Specific
- **Vehicle Registration:** Vahan database (mandatory for all commercial vehicles)
- **Homologation:** SIAM (Society of Indian Automobile Manufacturers)
- **Safety Standards:** Bureau of Indian Standards (BIS)
- **Emission Standards:** BS-VI compliance documentation

### International
- **Europe:** EU vehicle type approval (WVTA)
- **Americas:** EPA and DOT regulations
- **ASEAN:** Regional harmonization standards

**Reference:** [6]

## Data Quality Indicators

### High-Confidence Sources (Tier 1-2)
- Official OEM websites and datasheets
- Government registration databases
- Regulatory certification documents
- Manufacturer technical bulletins

### Medium-Confidence Sources (Tier 3)
- Commercial vehicle portals
- Dealer inventory systems
- Automotive media databases
- Industry association publications

### Lower-Confidence Sources (Tier 4-5)
- User reviews and forums
- Informal dealer information
- Secondary market listings
- LLM-inferred data

## Accessing Vehicle Data

### Quick Lookup Steps
1. **Manufacturer Website**
   - Search for model name + "specifications"
   - Download technical brochures (PDF)
   - Check FAQ sections

2. **Government Verification**
   - Use Vahan portal with vehicle registration number
   - Check MoRTH database for homologation status
   - Verify ICAT/ARAI certification

3. **Market Research**
   - Check commercial vehicle portals for pricing
   - Compare specifications across dealer listings
   - Review industry reports and benchmarks

### Specific Examples
- **Tata Motors:** me.tatamotors.com/blog/commercial-vehicles
- **Ashok Leyland:** ashokleyland.com (specifications section)
- **Mahindra Commercial:** mahindratrucksandbuses.com
- **Volvo Trucks India:** volvotrucks.in/specifications
- **BharatBenz:** bharatbenz.com/vehicles (Daimler commercial brand)

## Reference Citations

1. https://www.sagarinfotech.com/blog-details/gvw-of-vehicle-guide-india
2. https://motorfloor.com/blog/commercial-vehicle-weights/
3. https://blog.fleetable.tech/gvw-gross-vehicle-weight-of-indian-trucks/
4. https://transportbook.in/features/vahan-info
5. https://www.ford.com/support/how-tos/owner-resources/vehicle-specifications/what-is-the-payload-capacity/
6. https://trucksfloor.com/en/bs-vi
7. https://www.trucksbuses.com/blog/Commercial-Vehicle-Weight-Concept
8. https://me.tatamotors.com/blog/what-is-a-commercial-vehicle
9. https://kanifnathenterprises.net/complete-guide-to-technical-specifications-for-car-manufacturers-ais-codes-compliance/
10. https://brainly.in/question/59493060
11. https://www.fr8.in/blog/gvw-gross-vehicle-weight-of-trucks/

## Integration Notes

These sources are integrated into the portfolio generation pipeline:
- **Tier 1**: Official OEM sources
- **Tier 2**: Government portals (Vahan, MoRTH, ICAT, ARAI)
- **Tier 3**: Commercial vehicle sites (TruckDekho, Truck Junction, etc.)
- **Tier 4**: Dealer/distributor catalogs
- **Tier 5**: LLM-based inference (Gemini)
- **Tier 5.5**: Web search recovery (Tavily)
- **Tier 6**: Industry heuristics and defaults

**Note:** AI can make mistakes, so always double-check responses with official manufacturer documentation.
