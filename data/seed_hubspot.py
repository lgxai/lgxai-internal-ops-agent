"""
Seed HubSpot with 30 realistic property maintenance deals.
Run once: python data/seed_hubspot.py
"""
import os
import json
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent.parent.parent / ".env")

HUBSPOT_TOKEN = os.environ["HUBSPOT_ACCESS_TOKEN"]
BASE = "https://api.hubapi.com"
HEADERS = {"Authorization": f"Bearer {HUBSPOT_TOKEN}", "Content-Type": "application/json"}

DEALS = [
    {
        "name": "Flat roof replacement — 14 Maple Street, Manchester",
        "stage": "closedwon",
        "amount": 4850,
        "close_date": "2024-11-15",
        "job_type": "Flat Roof Replacement (EPDM)",
        "address": "14 Maple Street, Manchester, M1 4PL",
        "notes": "62sqm flat roof, single-storey rear extension. Existing torch-on felt had failed at all seams — significant ponding visible. Stripped back to deck, 2 sheets of OSB deck replaced (soft). Installed 50mm PIR + EPDM fully bonded system. New 110mm outlet. Lead flashing at party wall abutment replaced. No scaffolding needed — ground-level access only. Client very happy, paid same day. Good reference job for flat roof EPDM work.",
    },
    {
        "name": "Pitched roof re-tile — 88 Victoria Road, Salford",
        "stage": "closedwon",
        "amount": 9200,
        "close_date": "2024-10-03",
        "job_type": "Pitched Roof Re-tile",
        "address": "88 Victoria Road, Salford, M6 8LL",
        "notes": "Full re-tile, 3-bed semi, approx 95sqm. Marley Ludlow Plus concrete tiles (charcoal). All battens replaced, new Klober Permo Air membrane. Dry-fix ridge system. Lead valleys and chimney flashings renewed. Scaffolding 2 weeks (subcontracted, £680). Rafter feet inspection — 3 replaced at £65 each. Insurance job — Aviva claim, adjuster Patricia Walsh. Supplemental submitted for rafter feet — approved. Job ran 1 day over due to weather.",
    },
    {
        "name": "Gutter replacement — Commercial Unit B3, Trafford Park",
        "stage": "closedwon",
        "amount": 2100,
        "close_date": "2024-09-18",
        "job_type": "Gutter Replacement (Commercial)",
        "address": "Unit B3, Trafford Park Industrial Estate, Manchester, M17 1PQ",
        "notes": "150mm box section gutter, 70 linear metres. Cast iron replacement with uPVC box profile (client wanted like-for-like look). MEWP hired for access (£320/day, 1 day). 4 downpipes replaced, outlets re-routed to existing drainage. Commercial rate applied (15% uplift). Client is property manager — 8 units in portfolio, good repeat business potential. Invoice paid net 30.",
    },
    {
        "name": "Emergency roof repair — 32 Church Lane, Didsbury",
        "stage": "closedwon",
        "amount": 780,
        "close_date": "2024-08-22",
        "job_type": "Emergency Roof Repair",
        "address": "32 Church Lane, Didsbury, Manchester, M20 6RA",
        "notes": "Emergency callout — storm damage, 3 broken ridge tiles, 8 slipped plain tiles. Attended within 4 hours. Temporary tarp deployed overnight. Permanent repair next day — 3 new ridge tiles re-bedded (dry-fix mortar), 8 tiles re-fixed with clips. £150 callout fee + time and materials. Client was anxious — good communication important. Wrote permanent repair report, no further works needed.",
    },
    {
        "name": "Flat roof replacement — Langley House, Wythenshawe",
        "stage": "closedwon",
        "amount": 11400,
        "close_date": "2024-07-30",
        "job_type": "Flat Roof Replacement (EPDM)",
        "address": "Langley House, Simonsway, Wythenshawe, M22 9JT",
        "notes": "Large commercial flat roof, 142sqm, community centre. Existing built-up felt system — 4 layers stripped. Full deck inspection — 6 sheets OSB replaced. 100mm PIR insulation (thermal upgrade, planning condition). EPDM fully bonded. 4 new outlets, parapet wall coping stones re-bedded. Scaffolding 3 weeks. Asbestos survey pre-start — clear. Job value largest to date. Good reference for commercial flat roof.",
    },
    {
        "name": "Repointing — 7-11 Albert Square, Manchester",
        "stage": "closedwon",
        "amount": 5600,
        "close_date": "2024-06-14",
        "job_type": "External Repointing",
        "address": "7-11 Albert Square, Manchester, M2 5PF",
        "notes": "Victorian terrace conversion, 3 units. Pre-1920 brickwork — NHL 3.5 lime mortar specified by architect. 140sqm front elevation + 60sqm rear. Scaffold 2 weeks. Mortar colour matched to existing (buff sand, local batch). Minor spalling to 12 bricks — pinned and consolidant applied. Client: commercial landlord, satisfied with finish. Paid in 2 milestones.",
    },
    {
        "name": "Pitched roof repair — 54 Oak Avenue, Stretford",
        "stage": "closedwon",
        "amount": 1250,
        "close_date": "2024-05-20",
        "job_type": "Pitched Roof Repair",
        "address": "54 Oak Avenue, Stretford, M32 8PL",
        "notes": "Partial re-tile rear slope, 22sqm. 60 tiles lifted and re-fixed with new clips, 15 tiles replaced (matching stock from SVR). Valleys relined with lead code 5. Gutters cleaned and leaking joint re-sealed. Fascia on rear — 3 lengths replaced. No scaffold — ladder access adequate for rear. Quick job, 1.5 days. Client asked about full front re-tile for next year.",
    },
    {
        "name": "DPC injection — 19 Beech Road, Chorlton",
        "stage": "closedwon",
        "amount": 1800,
        "close_date": "2024-04-11",
        "job_type": "Damp Proof Course",
        "address": "19 Beech Road, Chorlton, Manchester, M21 9EQ",
        "notes": "Rising damp — full ground floor perimeter, 38 linear metres. Drilled and injected Triton TT7 cream DPC. Walls hacked back 1.2m and re-rendered with sand and cement (SBR bonding coat, Limelite renovating plaster). Client had got 3 quotes — mid-range, won on reputation. Subcontracted plastering via Dave Brennan. Job completed in 2 days. 20-year guarantee issued.",
    },
    {
        "name": "Flat roof repair — 101 Deansgate, Manchester",
        "stage": "closedwon",
        "amount": 640,
        "close_date": "2024-03-05",
        "job_type": "Flat Roof Repair",
        "address": "101 Deansgate, Manchester, M3 2BW",
        "notes": "Patch repair to existing GRP flat roof — blister failure and crack at internal corner. Sanded and primed, new GRP laminate applied over affected area (approx 4sqm). Upstand re-dressed. Minimal disruption — roof accessed via internal hatch. Office building, works carried out outside business hours (7am start). Commercial callout rate applied. Client satisfied, asked for annual inspection going forward.",
    },
    {
        "name": "Gutter and fascia — 22-28 Wilmslow Road, Fallowfield",
        "stage": "closedwon",
        "amount": 3400,
        "close_date": "2024-02-19",
        "job_type": "Gutter & Fascia Replacement",
        "address": "22-28 Wilmslow Road, Fallowfield, Manchester, M14 6TL",
        "notes": "HMO conversion, 6-bed. All original cast iron gutters replaced with uPVC Deepflow 112mm. Fascia and soffit replacement throughout — full perimeter, 84 linear metres. 2 rotten rafter feet replaced. Downpipes re-routed to comply with building regs. Client is landlord — wanted 25-year uPVC warranty. 2-day job with 2 operatives. No scaffold — ladder and work platform.",
    },
    {
        "name": "Insurance claim — storm damage, 5 Pine Close, Altrincham",
        "stage": "closedwon",
        "amount": 3950,
        "close_date": "2024-01-28",
        "job_type": "Pitched Roof Repair (Insurance)",
        "address": "5 Pine Close, Altrincham, WA14 4HN",
        "notes": "RSA insurance claim — storm event December 2023. 28 ridge tiles blown off, 14 slates cracked or missing. Attended day after storm for emergency make-safe (tarp). Full repair 2 weeks later once claim approved. Adjuster: Mark Higgins (RSA NW team). Scope matched insurance estimate — no supplemental needed. Works: new dry-fix ridge system, 14 replacement Welsh slates (SVR). Clean job, review left on Checkatrade (5 star).",
    },
    {
        "name": "Flat roof — new build garage, 63 Beresford Road, Sale",
        "stage": "closedwon",
        "amount": 1950,
        "close_date": "2023-12-12",
        "job_type": "Flat Roof (New Build)",
        "address": "63 Beresford Road, Sale, M33 4PG",
        "notes": "New garage construction, flat roof by main contractor — we were subcontracted for roofing. 28sqm EPDM on new OSB deck (provided by main contractor). 50mm PIR, fully bonded EPDM, lead upstand at house wall. Single outlet. Straightforward job. Works signed off by building inspector. Relationship with main contractor worth maintaining — could be repeat referrals.",
    },
    {
        "name": "Commercial re-roofing — Trafford Logistics Hub",
        "stage": "closedwon",
        "amount": 28500,
        "close_date": "2023-11-08",
        "job_type": "Large Commercial Flat Roof",
        "address": "Trafford Logistics Hub, Barton Dock Road, Eccles, M30 7RT",
        "notes": "Largest job to date — 380sqm industrial flat roof. Existing Mastic Asphalt over screed — full strip back. Structural engineer sign-off required for new loading (PIR insulation added weight). Sika Sarnafil PVC single ply system specified by client's architect. Sika approved installer status required — subcontracted main membrane to approved installer, we managed project and did prep/flashings. 4-week programme. Scaffolding and MEWP both used. Complex co-ordination. 10% contingency used (concealed structural corrosion). Good reference for large commercial.",
    },
    {
        "name": "Roof inspection report — 144 Burton Road, Withington",
        "stage": "closedwon",
        "amount": 195,
        "close_date": "2023-10-22",
        "job_type": "Roof Inspection",
        "address": "144 Burton Road, Withington, Manchester, M20 1JQ",
        "notes": "Pre-purchase survey for property buyer. Drone + ladder inspection. Found: ridge mortar failing (50% needs repointing), 6 cracked tiles, valley lead thinning (5–7 years life remaining), gutters overflowing (blocked). Report issued with photos and cost estimates. Client used report to renegotiate purchase price. No follow-on work yet but client now owns the property — likely to come back.",
    },
    {
        "name": "Render repair — 90 Fog Lane, Didsbury",
        "stage": "closedwon",
        "amount": 2200,
        "close_date": "2023-09-14",
        "job_type": "External Render Repair",
        "address": "90 Fog Lane, Didsbury, Manchester, M20 6SF",
        "notes": "Delaminating sand-cement render, south-west elevation. Hack off all loose render — 48sqm. Treat wall with SBR bonding coat. 2-coat sand/cement render finish (Limelite). Bellcast detail at base re-formed. No scaffold — hop-up and ladder access. Painted by client after (not in our scope). Minor cracking to adjacent render left — not in scope, noted in snagging doc. Client requested quote for full house re-render — pending.",
    },
    {
        "name": "Emergency — burst pipe damage to flat roof, Arndale area",
        "stage": "closedwon",
        "amount": 890,
        "close_date": "2023-08-30",
        "job_type": "Emergency Flat Roof Repair",
        "address": "14a Market Street, Manchester, M1 1PT",
        "notes": "Commercial unit — burst pipe on roof caused standing water to breach membrane seam. Emergency attend — pumped standing water, dried area, applied Sika emergency sealant tape over split seam (temporary). Issued full repair quote (£2,400 for membrane patch and perimeter re-seal) — client got competing quote and went elsewhere for permanent repair. Emergency works paid promptly.",
    },
    {
        "name": "Fascia only — 37 Alexandra Road South, Whalley Range",
        "stage": "closedwon",
        "amount": 420,
        "close_date": "2023-07-25",
        "job_type": "Fascia Replacement",
        "address": "37 Alexandra Road South, Whalley Range, Manchester, M16 8GH",
        "notes": "Partial fascia replacement — front only, 18 linear metres. Existing timber fascia rotten at 4 lengths. Replaced with 175mm white uPVC. Gutters re-hung on new fascia (existing gutters retained). Small job — 1 operative, half day. Below minimum job value but client was a referral from Wilmslow Road HMO job. Treated as goodwill — do not price below minimum for new clients.",
    },
    {
        "name": "Flat roof survey + patch — Hulme Community Hall",
        "stage": "closedwon",
        "amount": 1100,
        "close_date": "2023-06-18",
        "job_type": "Flat Roof Survey + Repair",
        "address": "Hulme Community Hall, Stretford Road, Manchester, M15 5FQ",
        "notes": "Charity client — community hall flat roof survey. 95sqm torch-on felt, ageing but largely intact. Found 3 blister failures and 2 open seams. Patch repaired all 5 areas with Icopal torch-on. Recommended full replacement within 3 years. Issued condition report. Charity budget constrained — offered staged approach. Will likely return for full replacement. Reduced rate applied (10% discount as goodwill for community sector).",
    },
    {
        "name": "Pitched roof — Victorian terrace, 2 Acacia Avenue, Fallowfield",
        "stage": "closedwon",
        "amount": 7800,
        "close_date": "2023-05-10",
        "job_type": "Pitched Roof Re-tile",
        "address": "2 Acacia Avenue, Fallowfield, Manchester, M14 5NL",
        "notes": "Full re-tile, Victorian terrace, 88sqm. Natural Welsh slate (500x250mm, SVR). Client specified slate to match neighbouring properties. All battens replaced. Lead valleys, chimney flashings, and all penetrations re-leaded. Dry-fix ridge. Scaffold 2 weeks. Rafter inspection — all sound. No supplementals. Client is an architect — very particular about specification and finish. Excellent result, received written testimonial.",
    },
    {
        "name": "Repointing — industrial unit, Openshaw",
        "stage": "closedwon",
        "amount": 3800,
        "close_date": "2023-04-04",
        "job_type": "Commercial Repointing",
        "address": "Unit 7, Pottery Lane Industrial Park, Openshaw, Manchester, M11 2SX",
        "notes": "Post-war brick construction (1950s), 95sqm repointing to 3 elevations. OPC mortar — post-1950, standard 1:1:6 mix. MEWP for upper sections (3 days). Owner expressed concern about water ingress from joints. Repointed and applied Stormdry masonry protection cream to north-facing elevation (most exposed). Client satisfied — no further water ingress reported on follow-up call.",
    },
    {
        "name": "Flat roof — rear extension, 77 Palatine Road, Northenden",
        "stage": "closedwon",
        "amount": 3200,
        "close_date": "2023-03-22",
        "job_type": "Flat Roof Replacement (EPDM)",
        "address": "77 Palatine Road, Northenden, Manchester, M22 4HH",
        "notes": "40sqm flat roof, kitchen/dining extension. Previous GRP had delaminated at perimeter — full replacement. Deck sound, no replacement needed. 50mm PIR, EPDM fully bonded. New 75mm outlet. Lead at party wall. Job done in 1.5 days. Client had tried patching GRP themselves — taught lesson in doing it properly first time. Good demo for the cost of deferred maintenance.",
    },
    {
        "name": "Gutter replacement — private school, Didsbury",
        "stage": "closedwon",
        "amount": 4600,
        "close_date": "2023-02-15",
        "job_type": "Gutter Replacement (Commercial)",
        "address": "Didsbury Prep School, Ford Lane, Didsbury, Manchester, M20 2PY",
        "notes": "Cast iron ogee gutters (original Victorian ironwork) — client wanted matching profile. Supplied and installed Brett Martin cast iron-effect uPVC ogee profile. 128 linear metres. 6 downpipes. Scaffold 1.5 weeks. School term time — works in school holidays only (February half-term). Commercial rate, 15% uplift. Facilities manager was excellent contact — potential for annual maintenance contract.",
    },
    {
        "name": "Quoted — large pitched roof, Heaton Moor",
        "stage": "closedlost",
        "amount": 13500,
        "close_date": "2024-12-01",
        "job_type": "Pitched Roof Re-tile",
        "address": "The Old Rectory, Heaton Moor Road, Stockport, SK4 4HZ",
        "notes": "Lost to competitor — undercut by £2,100. Client went with a sole trader. Natural slate job, 160sqm, Grade II listed building. We priced correctly including lime mortar, conservation officer consultation (heritage tiles required). Competitor likely cut corners on specification. Loss noted — do not reduce pricing to compete on price for heritage work. Our spec was correct.",
    },
    {
        "name": "Quoted — flat roof survey, Levenshulme",
        "stage": "closedlost",
        "amount": 180,
        "close_date": "2024-07-10",
        "job_type": "Roof Survey",
        "address": "66 Albert Road, Levenshulme, Manchester, M19 2FW",
        "notes": "Client wanted free survey — declined to charge (shouldn't have). Completed survey, found significant works needed (£6,500 estimate). Client never responded. Lesson: always charge for survey time, even £150. People who won't pay for a survey won't pay for the works.",
    },
    {
        "name": "In progress — flat roof, Ancoats apartment block",
        "stage": "qualifiedtobuy",
        "amount": 18000,
        "close_date": "2025-03-01",
        "job_type": "Large Flat Roof Replacement",
        "address": "Ancoats Lofts, Jersey Street, Manchester, M4 6JG",
        "notes": "250sqm flat roof, converted mill building. Surveyed December 2024 — existing built-up felt with severe ponding and 3 active leaks. Recommended Sika Sarnafil single ply. Structural engineer review underway (historic building). Awaiting SE report before finalising spec. Leaseholder committee involved — slow decision making. Quote valid until end of February 2025. Follow up weekly.",
    },
    {
        "name": "In progress — gutter contract, property management co.",
        "stage": "qualifiedtobuy",
        "amount": 8400,
        "close_date": "2025-02-15",
        "job_type": "Annual Gutter Maintenance Contract",
        "address": "Various — 12 properties, Manchester/Salford area",
        "notes": "Potential annual gutter cleaning and maintenance contract for Bridgewater Property Management. 12 residential properties, bi-annual clean + inspection + minor repairs. £700/property/year. Awaiting sign-off from their board. Spoke to James Whitfield (head of maintenance). Good pipeline opportunity — recurring revenue. If won, schedule spring and autumn cleans.",
    },
    {
        "name": "Quoted — DPC and render, Gorton terrace",
        "stage": "qualifiedtobuy",
        "amount": 4200,
        "close_date": "2025-01-20",
        "job_type": "DPC + Render",
        "address": "14 Clowes Street, Gorton, Manchester, M18 8EG",
        "notes": "Rising damp + delaminating front render. Quote includes DPC injection (28 linear metres) + hack off and re-render front elevation (35sqm). Client has had damp for 2 years, finally decided to act. Price sensitivity flagged — offered staged payment. Quote submitted, following up next week.",
    },
    {
        "name": "Inspection pending — school roof, Moss Side",
        "stage": "appointmentscheduled",
        "amount": 0,
        "close_date": "2025-02-01",
        "job_type": "Commercial Roof Survey",
        "address": "St. Bede's Primary School, Greame Street, Moss Side, Manchester, M14 4WT",
        "notes": "Referral from Didsbury Prep School facilities manager. Head teacher contacted us about ageing flat roof (unknown size, possibly 200sqm+). Site visit booked for next week. Approach: full condition survey, phased works recommendation (not just a quote for full replacement). Good opportunity to build relationship with school estate.",
    },
    {
        "name": "New enquiry — residential pitched roof, Bramhall",
        "stage": "appointmentscheduled",
        "amount": 0,
        "close_date": "2025-02-10",
        "job_type": "Pitched Roof Re-tile",
        "address": "42 Macclesfield Road, Bramhall, Stockport, SK7 2AA",
        "notes": "Enquiry via website. 4-bed detached, pitched roof — owner says several tiles slipping and gutters leaking. Site visit scheduled. Likely a partial re-tile or full re-tile depending on condition. Bramhall is good postcode — client likely has budget. Prepare thorough inspection report to demonstrate quality.",
    },
    {
        "name": "Enquiry — flat roof, Salford office conversion",
        "stage": "appointmentscheduled",
        "amount": 0,
        "close_date": "2025-02-20",
        "job_type": "Commercial Flat Roof",
        "address": "Chapel Street, Salford, M3 5JL",
        "notes": "Developer converting 4-storey office to residential. Needs flat roof replacement as part of conversion. Architect-specified EPDM system. Approx 180sqm. Early stage — no structural drawings yet. Meeting next week with developer and architect. Large potential value. Ensure we're prepared with commercial references (Trafford Logistics Hub is the key one to mention).",
    },
]


def get_pipeline_stage_id(stage_label: str) -> str:
    # Stage IDs from this portal's default pipeline
    mapping = {
        "appointmentscheduled": "5250308320",  # Lead Captured
        "qualifiedtobuy": "5250308321",         # Qualified to buy
        "closedwon": "5250308323",              # Deal Won
        "closedlost": "5250308326",             # Deal Lost
    }
    return mapping.get(stage_label, "5250308320")


def create_deal(deal: dict) -> str:
    close_ts = int(
        __import__("datetime").datetime.strptime(deal["close_date"], "%Y-%m-%d").timestamp() * 1000
    )
    payload = {
        "properties": {
            "dealname": deal["name"],
            "dealstage": get_pipeline_stage_id(deal["stage"]),
            "amount": str(deal["amount"]) if deal["amount"] else "0",
            "closedate": str(close_ts),
            "description": f"Job Type: {deal['job_type']}\nAddress: {deal['address']}\n\nNotes: {deal['notes']}",
        }
    }
    r = requests.post(f"{BASE}/crm/v3/objects/deals", headers=HEADERS, json=payload)
    r.raise_for_status()
    return r.json()["id"]


def add_note(deal_id: str, note_text: str):
    # Create engagement note
    payload = {
        "properties": {
            "hs_note_body": note_text,
            "hs_timestamp": str(int(__import__("time").time() * 1000)),
        }
    }
    r = requests.post(f"{BASE}/crm/v3/objects/notes", headers=HEADERS, json=payload)
    r.raise_for_status()
    note_id = r.json()["id"]

    # Associate note with deal
    assoc_payload = [{"to": {"id": deal_id}, "types": [{"associationCategory": "HUBSPOT_DEFINED", "associationTypeId": 214}]}]
    requests.put(
        f"{BASE}/crm/v4/objects/notes/{note_id}/associations/deals",
        headers=HEADERS,
        json=assoc_payload,
    )


def main():
    print(f"Seeding {len(DEALS)} deals into HubSpot...")
    created = []
    for i, deal in enumerate(DEALS):
        try:
            deal_id = create_deal(deal)
            add_note(deal_id, deal["notes"])
            created.append({"id": deal_id, "name": deal["name"], "job_type": deal["job_type"], "address": deal["address"]})
            print(f"  [{i+1}/{len(DEALS)}] {deal['name'][:60]}")
            time.sleep(0.15)  # stay well under rate limit
        except requests.HTTPError as e:
            print(f"  ERROR on deal {i+1}: {e.response.text}")

    # Save deal IDs for reference
    out = Path(__file__).parent / "deal_ids.json"
    out.write_text(json.dumps(created, indent=2))
    print(f"\nDone. {len(created)} deals created. IDs saved to {out}")


if __name__ == "__main__":
    main()
