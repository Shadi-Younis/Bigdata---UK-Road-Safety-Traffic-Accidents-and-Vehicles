# Stage D – Graph DB

## 1. Graph Database Schema

In this stage, we modeled the data as a **Graph Database** in order to represent the relationships between accidents,
vehicles, and locations in a natural and intuitive way.

The **Accident** node was chosen as the central entity, as it represents the main event and contains essential
information such as date, time, accident severity, number of vehicles, and number of casualties.

Each **Vehicle** node represents a vehicle involved in an accident and is connected to the accident using
the **INVOLVED_IN** relationship.  
Each accident occurs at exactly one **Location**, which is modeled as a separate node and connected using
the **OCCURRED_AT** relationship.

This model enables efficient analysis of accident patterns based on time and location, such as identifying high-risk hours or locations with frequent accidents.

---

## 2. Nodes and Properties

### Accident
- `Accident_Index` (ID)
- `accident_date`
- `Time`
- `Accident_Severity`
- `Number_of_Vehicles`
- `Number_of_Casualties`

### Vehicle
- `Vehicle_Type`
- `Age_of_Vehicle`
- `Fuel_Type`

### Location
- `Speed_limit`
- `Urban_or_Rural_Area`
- `Local_Authority_District`

---

## 3. Relationships

- **Vehicle — INVOLVED_IN → Accident**  
  One accident may involve multiple vehicles, while each vehicle belongs to a single accident.

- **Accident — OCCURRED_AT → Location**  
  Each accident occurs at one location, while a single location may be associated with multiple accidents over time.

---

## 4. Mini Example Graph (Real Data)

The following is a real data example taken from the dataset.

### Accident
- `Accident_Index`: 200501BS00001  
- `accident_date`: 1/4/2005  
- `Time`: 17:42  
- `Accident_Severity`: Serious  
- `Number_of_Vehicles`: 1  
- `Number_of_Casualties`: 0  

### Vehicle (example)
- `Vehicle_Type`: Car  
- `Age_of_Vehicle`: 5  
- `Fuel_Type`: Petrol  

### Location
- `Speed_limit`: 30  
- `Urban_or_Rural_Area`: Urban  
- `Local_Authority_District`: Kensington and Chelsea  

**Relationships:**
- Vehicle — INVOLVED_IN → Accident  
- Accident — OCCURRED_AT → Location  

---

## 5. Cardinality Explanation

The numbers displayed next to the arrows represent the **cardinality** between nodes.

We used `0..*` to allow flexibility in the model, meaning that a single location may have zero or more accidents,

while each accident is associated with exactly one location (`1`).  
Similarly, one accident may involve multiple vehicles, while each vehicle is linked to a single accident only.

---

## Summary

- Graph schema defined clearly
- Nodes, relationships, and properties identified
- Real data example included
- No code required, as requested
- Ready for submission and presentation
