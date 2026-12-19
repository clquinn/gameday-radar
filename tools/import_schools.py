"""Builds data/schools/<STATE>.json: every US high school, from the free, public-domain lists of the
National Center for Education Statistics (public: Common Core of Data; private: Private School Survey)."""
import csv, io, json, sys, urllib.parse, urllib.request, zipfile, collections
PUB = "https://services1.arcgis.com/Ua5sjt3LWTPigjyD/arcgis/rest/services/School_Characteristics_Current/FeatureServer/0"
PSS = ["https://nces.ed.gov/surveys/pss/zip/pss2324_pu_csv.zip", "https://nces.ed.gov/surveys/pss/zip/pss2122_pu_csv.zip"]
def get(u, raw=False):
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "GameDayRadar school import"}), timeout=90).read()
            return b if raw else json.loads(b)
        except Exception as e: err = e
    raise err
if "probe" in sys.argv:
    for PUB in (PUB, PUB.replace("arcgis/rest", "ArcGIS/rest"), "https://nces.ed.gov/opengis/rest/services/K12_School_Locations/EDGE_ADMINDATA_PUBLICSCH_2324/MapServer/0", "https://nces.ed.gov/opengis/rest/services/K12_School_Locations/EDGE_ADMINDATA_PUBLICSCH_2223/MapServer/0", "https://nces.ed.gov/opengis/rest/services/K12_School_Locations/EDGE_ADMINDATA_PUBLICSCH_2122/MapServer/0"):
        try:
            d = get(PUB + "?f=json")
            if "fields" in d: break
            print("no:", PUB, json.dumps(d)[:200])
        except Exception as e: print("no:", PUB, e)
    print("PUB", PUB, d.get("name"), d.get("maxRecordCount"), [f["name"] for f in d.get("fields", [])])
    for f in ("SCHOOL_LEVEL", "STATUS", "SCHOOL_TYPE_TEXT", "VIRTUAL", "GSHI"):
        try: print(f, [list(x["attributes"].values()) for x in get(PUB + "/query?" + urllib.parse.urlencode(dict(where="1=1", groupByFieldsForStatistics=f, outStatistics=json.dumps([dict(statisticType="count", onStatisticField="OBJECTID", outStatisticFieldName="n")]), f="json")))["features"]][:30])
        except Exception as e: print(f, e)
    print(get(PUB + "/query?" + urllib.parse.urlencode(dict(where="SCH_NAME='Mission Viejo High'", outFields="*", f="json")))["features"][:1])
    for u in PSS:
        try:
            z = zipfile.ZipFile(io.BytesIO(get(u, True))); print(u, z.namelist())
            t = z.read([n for n in z.namelist() if n.lower().endswith(".csv")][0]).decode("latin-1"); r = list(csv.DictReader(io.StringIO(t)))
            print(len(r), [c for c in r[0] if not c[0] in "PFR" or len(c) > 5]); print([x for x in r if "MATER DEI" in x.get("PINST", "").upper() and x.get("PSTABB") == "CA"][:1])
            break
        except Exception as e: print(u, e)
