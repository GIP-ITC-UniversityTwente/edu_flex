"""Build the long-input eval suite (eval/long_cases.jsonl) from synthetic profiles.

The frontend's profile picker sends one sentence built from occupational
profiles (frontend api.service.ts, generateFromProfiles):
    My current profile is {source titles} with skills: {all source skills}.
    I would like my target profile to be {target title} with skills: {all target skills}
Stored profiles have up to 95 skills of about 90 characters each, so these
descriptions reach 21k characters (measured 2026-12-11). Every profile here is
fictional (D11): a few hand-written anchor skills that carry its meaning, then
generic workplace filler (no domain words), deterministically, to reach the
case's length. The anchors alone define the labels.

Each long case has a short control: the same profiles with only their first
anchor skills, so length can be judged on its own (`kind` long / long-control,
`pair` links the two). Labels are drafted by Claude for owner review.
    python -m eval.build_long_cases        # writes eval/long_cases.jsonl, prints lengths
"""
import json
import random
from pathlib import Path

EVAL_DIR = Path(__file__).parent
SHORT_ANCHORS = 3  # anchor skills per profile in a control case
MAX_FILLER = 91  # stored profiles have at most 95 skills: 4 anchors + 91

# Filler vocabulary: "{verb} {object} {context}", shared by every profile and
# deliberately free of domain words (option b, 2026-12-11). The first suite drew
# filler from each profile's field, so target filler named real target skills that
# the labels (anchors only) did not list, and listing them scored as a miss. With
# generic filler, a target skill beyond the anchors is over-extraction.
FILLER = (["Plan", "Organise", "Communicate", "Document", "Coordinate", "Prioritise",
           "Review", "Share"],
          ["own work tasks", "team meetings", "project deadlines", "written reports",
           "feedback from colleagues", "the onboarding of new colleagues",
           "internal procedures", "questions from clients"],
          ["in a small team", "under time pressure", "in English and Dutch",
           "with attention to detail", "across departments", "in a hybrid work setting"])

# title, anchor skills (hand-written; the first SHORT_ANCHORS go in the controls)
P = {
    "surveyor": ("Land Surveyor", [
        "Operate total stations and GNSS receivers for cadastral and engineering surveys",
        "Process survey measurements and adjust control networks with least squares",
        "Produce AutoCAD drawings of parcels, buildings and terrain",
        "Interpret land registry documents and legal boundary descriptions"]),
    "gis_analyst": ("GIS Analyst", [
        "Perform spatial analysis such as overlay, buffering and network analysis in a GIS",
        "Design thematic maps and cartographic products for decision makers",
        "Manage spatial databases and geodata quality",
        "Automate geoprocessing workflows with Python scripts"]),
    "planner": ("Urban Planner", [
        "Prepare zoning and land use plans for municipalities",
        "Lead participation processes with residents and stakeholders",
        "Assess the spatial impact of housing and mobility projects",
        "Write policy advice for city councils"]),
    "twin": ("Urban Digital Twin Specialist", [
        "Build 3D city models and digital twins from geospatial data",
        "Process lidar point clouds into building and terrain models",
        "Model future urban scenarios and their spatial effects",
        "Integrate sensor data streams into city dashboards"]),
    "agronomist": ("Agronomist", [
        "Advise farmers on crop nutrition, soil fertility and crop protection",
        "Design and evaluate field trials for new crop varieties",
        "Interpret soil analyses and plan fertiliser applications",
        "Keep up with agricultural regulations and subsidies"]),
    "uav_agri": ("UAV Precision Agriculture Specialist", [
        "Plan and fly drone missions over agricultural fields",
        "Process multispectral UAV imagery into crop health and vegetation index maps",
        "Turn crop maps into variable-rate application plans",
        "Combine weather forecasts with field data for farm decisions"]),
    "developer": ("Software Developer", [
        "Develop web applications in Java and TypeScript",
        "Design relational databases and write SQL",
        "Build and document REST APIs",
        "Set up continuous integration and deployment pipelines"]),
    "geoweb": ("Geospatial Web Developer", [
        "Develop interactive web maps with OpenLayers or Leaflet",
        "Publish geodata through OGC web services and APIs",
        "Store and query spatial data in PostGIS",
        "Build geospatial web applications with open source tools"]),
    "civil": ("Civil Engineer", [
        "Design drainage systems, culverts and small hydraulic structures",
        "Calculate structural loads for bridges and retaining walls",
        "Prepare technical drawings and bills of quantities",
        "Supervise construction works on site"]),
    "hydrologist": ("Hydrologist", [
        "Analyse rainfall and river discharge time series",
        "Calibrate rainfall-runoff and groundwater models",
        "Report on water balance and drought conditions",
        "Maintain gauge station networks"]),
    "flood": ("Flood Risk Analyst", [
        "Map flood hazard and exposure with geospatial data",
        "Model flood scenarios and their impact on people and assets",
        "Assess multi-hazard risk and community resilience",
        "Advise on risk reduction and early warning"]),
    "data_analyst": ("Data Analyst", [
        "Analyse business data with SQL, Excel and Python pandas",
        "Build dashboards and reports in Power BI",
        "Apply descriptive statistics and regression analysis",
        "Clean and combine data from different sources"]),
    "geoml": ("Geospatial Machine Learning Engineer", [
        "Train deep learning models for satellite image segmentation and classification",
        "Engineer spatial features and validate models with spatial cross-validation",
        "Process big geodata on distributed and cloud platforms",
        "Deploy geospatial AI models into production"]),
    "env_scientist": ("Environmental Scientist", [
        "Write environmental impact assessments",
        "Sample water, soil and air quality",
        "Apply environmental legislation and permits",
        "Report monitoring results to authorities"]),
    "ecologist": ("Field Ecologist", [
        "Survey vegetation and animal populations in the field",
        "Assess habitat condition in protected areas",
        "Identify plant and bird species",
        "Record observations in field databases"]),
    "eo_monitor": ("Earth Observation Specialist for Environmental Monitoring", [
        "Monitor land cover change with satellite image time series",
        "Retrieve vegetation parameters from optical and radar remote sensing",
        "Map ecosystems and deforestation from Earth observation data",
        "Validate remote sensing products with field data"]),
    "geo_tech": ("Geology Technician", [
        "Log drill cores and describe rock samples",
        "Prepare samples for geochemical laboratory analysis",
        "Map geological outcrops in the field",
        "Maintain sample databases"]),
    "mining": ("Mining Engineer", [
        "Plan open-pit mine development and production schedules",
        "Estimate ore reserves from drilling data",
        "Assess slope stability and mine safety",
        "Manage environmental permits for mining sites"]),
    "geo_rs": ("Geological Remote Sensing Specialist", [
        "Map minerals and alteration zones from multispectral and hyperspectral imagery",
        "Apply thermal infrared remote sensing to geological mapping",
        "Use radar interferometry to monitor ground deformation",
        "Support mineral exploration with remote sensing data"]),
    "gis_tech": ("GIS Technician", [
        "Digitise and edit vector data in ArcGIS and QGIS",
        "Maintain address and utility network databases",
        "Produce standard map series",
        "Georeference scanned maps and aerial photos"]),
    "cartographer": ("Cartographer", [
        "Design topographic and thematic maps",
        "Generalise map data for different scales",
        "Prepare maps for print and web",
        "Apply colour, typography and symbol design to maps"]),
    "eo_expert": ("Earth Observation Expert", [
        "Process and analyse optical satellite imagery",
        "Apply radar remote sensing for mapping and monitoring",
        "Classify images with machine learning",
        "Fuse Earth observation data with GIS data for resource monitoring"]),
    "teacher": ("Secondary School Geography Teacher", [
        "Teach geography to secondary school pupils",
        "Use maps and atlases in lessons",
        "Organise field trips",
        "Assess pupils' work"]),
    "disaster": ("Disaster Risk Analyst", [
        "Assess hazard, exposure and vulnerability for disaster risk",
        "Map multi-hazard risk with geospatial data",
        "Plan disaster response and resilient reconstruction",
        "Advise cities on disaster resilience"]),
}

# id, sources, target, filler skills per source profile, per target profile, labels
CASES = [
    ("long-001", ["surveyor"], "gis_analyst", 10, 10,
     ["Land Surveying", "GNSS", "Total Station", "AutoCAD"],
     ["GIS", "Spatial Analysis", "Cartography", "Spatial Databases", "Python"],
     ["202500029", "202500039", "202001457", "202001458", "202500274", "202300138"]),
    ("long-002", ["planner"], "twin", 25, 15,
     ["Urban Planning", "Zoning", "Stakeholder Participation", "Policy Advice"],
     ["3D City Modelling", "Digital Twins", "Point Cloud Processing", "Urban Scenario Modelling"],
     ["202500095", "202500048", "202500065", "202500058", "202500060"]),
    ("long-003", ["agronomist"], "uav_agri", 35, 25,
     ["Agronomy", "Crop Nutrition", "Soil Fertility", "Field Trials"],
     ["UAV Operation", "Multispectral Imaging", "Precision Agriculture", "Vegetation Indices"],
     ["GEOVERSITY-9", "GEOVERSITY-10", "202500057", "201900053", "GEOVERSITY-11"]),
    ("long-004", ["developer"], "geoweb", 45, 35,
     ["Java", "TypeScript", "SQL", "REST APIs", "CI/CD"],
     ["Web Mapping", "OGC Web Services", "PostGIS", "Geospatial Web Development"],
     ["202500056", "GEOVERSITY-6", "202500046"]),
    ("long-005", ["civil", "hydrologist"], "flood", 30, 40,
     ["Civil Engineering", "Hydraulic Design", "Hydrology", "Hydrological Modelling"],
     ["Flood Risk Mapping", "Hazard Modelling", "Multi-Hazard Risk Assessment", "Early Warning"],
     ["202500074", "202500088", "202001493", "202500077", "202500075", "202500063"]),
    ("long-006", ["data_analyst"], "geoml", 70, 50,
     ["Data Analysis", "SQL", "Python", "Power BI", "Statistics"],
     ["Deep Learning", "Image Segmentation", "Geospatial Machine Learning", "Big Geodata Processing"],
     ["202500047", "202500049", "202500370", "202500051", "201900065"]),
    ("long-007", ["env_scientist", "ecologist"], "eo_monitor", 45, 60,
     ["Environmental Impact Assessment", "Environmental Sampling", "Field Surveys", "Species Identification"],
     ["Satellite Image Time Series", "Land Cover Change", "Vegetation Remote Sensing", "Ecosystem Mapping"],
     ["202200017", "202500083", "202500052", "GEOVERSITY-2", "201500062"]),
    ("long-008", ["geo_tech", "mining"], "geo_rs", 60, 70,
     ["Core Logging", "Geological Mapping", "Mine Planning", "Ore Reserve Estimation"],
     ["Mineral Mapping", "Hyperspectral Remote Sensing", "Thermal Infrared Remote Sensing", "Radar Interferometry"],
     ["GEOVERSITY-1", "201900043", "202500053", "201900058"]),
    ("long-009", ["gis_tech", "surveyor", "cartographer"], "eo_expert", 91, 91,
     ["GIS", "Digitising", "Land Surveying", "Cartography"],
     ["Optical Remote Sensing", "Radar Remote Sensing", "Image Classification", "Earth Observation"],
     ["201500062", "202500039", "202500042", "202500043", "201900065", "202500053"]),
    ("long-010", ["teacher"], "disaster", 20, 91,
     ["Teaching", "Geography", "Fieldwork"],
     ["Disaster Risk Assessment", "Multi-Hazard Risk Mapping", "Disaster Response", "Resilience Planning"],
     ["202500087", "202500063", "202500088", "202500074", "GEOVERSITY-13", "202001493"]),
]


def filler(n, pool):
    """n generic filler skills, drawn without replacement so none repeats in a description."""
    assert n <= MAX_FILLER, n
    out, pool[:] = pool[:n], pool[n:]
    return out


def skills(key, n_filler, pool, short):
    title, anchors = P[key]
    if short:
        return anchors[:SHORT_ANCHORS]
    return anchors + filler(n_filler, pool)


def describe(sources, target, n_src, n_tgt, short, seed):
    """The frontend's sentence (generateFromProfiles / generateFromDescriptions)."""
    verbs, objects, contexts = FILLER
    pool = [f"{v} {o} {c}" for v in verbs for o in objects for c in contexts]
    random.Random(seed).shuffle(pool)
    source_titles = ", ".join(P[s][0] for s in sources)
    source_skills = [x for s in sources for x in skills(s, n_src, pool, short)]
    target_skills = skills(target, n_tgt, pool, short)
    current = source_titles + (f" with skills: {', '.join(source_skills)}" if source_skills else "")
    goal = P[target][0] + (f" with skills: {', '.join(target_skills)}" if target_skills else "")
    return f"My current profile is {current}. I would like my target profile to be {goal}"


def build():
    cases = []
    for i, (cid, sources, target, n_src, n_tgt, cur, tgt, acceptable) in enumerate(CASES):
        for short in (False, True):
            cases.append({
                "id": cid + ("-short" if short else ""),
                "kind": "long-control" if short else "long",
                "pair": cid,
                "description": describe(sources, target, n_src, n_tgt, short, seed=1000 + i),
                "expected_current_skills": cur,
                "expected_target_skills": tgt,
                "acceptable_courses": acceptable,
                "must_not_include": [],
                "notes": "Synthetic profiles (D11), built by eval/build_long_cases.py. "
                         "Generic filler (option b). Labels drafted by Claude 2026-12-11; owner review pending.",
            })
    return cases


def main():
    cases = build()
    out = EVAL_DIR / "long_cases.jsonl"
    out.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases), encoding="utf-8")
    for c in cases:
        print(f"{c['id']:16} {len(c['description']):6,} characters")
    print(f"Wrote {out.relative_to(EVAL_DIR.parent)} ({len(cases)} cases)")


if __name__ == "__main__":
    main()
