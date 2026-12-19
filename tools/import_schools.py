"""Builds data/schools/<STATE>.json and index.json: every US high school we can place on a map.

Sources, both free and in the public domain, from the National Center for Education Statistics:
  public schools   Common Core of Data, 2021-22 (the newest year on their map server)
  private schools  Private School Survey, 2023-24 (only schools that answered the survey)
Kept: open schools with a 12th grade and at least 20 students in grades 9-12.
Left out: fully online, alternative and special education schools.
Each school: [id, name, city, zip, county, latitude, longitude, students in 9-12, "public"/"private"]
"""
import csv, io, json, os, re, time, urllib.parse, urllib.request, zipfile
PUB = "https://nces.ed.gov/opengis/rest/services/K12_School_Locations/EDGE_ADMINDATA_PUBLICSCH_2122/MapServer/0/query?"
PSS = "https://nces.ed.gov/surveys/pss/zip/pss2324_pu_csv.zip"
STATES = set("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split())
MIN = 20

def get(url):
    for i in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "GameDayRadar school import"}), timeout=120).read()
        except Exception as e:
            err = e; time.sleep(3 * (i + 1))
    raise err

num = lambda v: max(0, int(float(v))) if str(v or "").strip() not in ("", "None") else 0
KEEP = {"HS": "High School", "H S": "High School", "HIGH SCH": "High School", "H.S.": "High School"}
def title(s):
    s = re.sub(r"\s+", " ", s).strip()
    if s.isupper() or s.islower():
        s = re.sub(r"[A-Za-z][A-Za-z'’]*", lambda m: m.group(0).capitalize(), s.lower())
        s = re.sub(r"\b(Of|The|And|For|At|In|On|De|La|Del)\b", lambda m: m.group(0).lower(), s)
        s = re.sub(r"\b(Ii|Iii|Iv|Jfk|Stem|Usa|Ymca)\b", lambda m: m.group(0).upper(), s)
        s = re.sub(r"\bMc([a-z])", lambda m: "Mc" + m.group(1).upper(), s)
        s = re.sub(r"\bO'([a-z])", lambda m: "O'" + m.group(1).upper(), s)
        s = s[:1].upper() + s[1:]
    return s
def school(s):
    s = re.sub(r"\b(H\.?\s?S\.?|Hs|High Sch|Sr High|Senior High)$", lambda m: "Senior High School" if m.group(0).lower().startswith(("sr", "senior")) else "High School", title(s))
    return s + " School" if re.search(r"\bHigh$", s) else s

out, dropped = {}, {"no location": 0, "duplicate": 0}
def add(st, row):
    if not (17 < row[5] < 72 and -180 < row[6] < -65): dropped["no location"] += 1; return
    key = (re.sub(r"[^a-z]", "", row[1].lower()), row[3])
    group = out.setdefault(st, {})
    if key in group: dropped["duplicate"] += 1
    if key not in group or group[key][7] < row[7]: group[key] = row

seen = 0; offset = 0
fields = "NCESSCH,SCH_NAME,LCITY,LSTATE,LZIP,NMCNTY,VIRTUAL,STATUS,SCHOOL_TYPE_TEXT,G09,G10,G11,G12,LATCOD,LONCOD"
while True:
    d = json.loads(get(PUB + urllib.parse.urlencode(dict(where="G12 > 0", outFields=fields, returnGeometry="false", orderByFields="OBJECTID", resultOffset=offset, resultRecordCount=2000, f="json"))))
    if "features" not in d: raise SystemExit("unexpected answer: " + json.dumps(d)[:300])
    for a in (f["attributes"] for f in d["features"]):
        seen += 1
        n = sum(num(a[g]) for g in ("G09", "G10", "G11", "G12"))
        if a["LSTATE"] in STATES and str(a["STATUS"]) in "13458" and a["VIRTUAL"] != "Full Virtual" and a["SCHOOL_TYPE_TEXT"] in ("Regular school", "Career and Technical School") and n >= MIN:
            add(a["LSTATE"], [a["NCESSCH"], school(a["SCH_NAME"]), title(a["LCITY"]), str(a["LZIP"])[:5].zfill(5), re.sub(r" (County|Parish|Borough|Census Area|Municipality)$", "", a["NMCNTY"] or ""), round(a["LATCOD"] or 0, 4), round(a["LONCOD"] or 0, 4), n, "public"])
    offset += len(d["features"])
    if len(d["features"]) < 2000 and not d.get("exceededTransferLimit"): break
print("public schools with a 12th grade:", seen)

z = zipfile.ZipFile(io.BytesIO(get(PSS)))
rows = list(csv.DictReader(io.StringIO(z.read([n for n in z.namelist() if n.lower().endswith(".csv")][0]).decode("latin-1"))))
for a in rows:   # P270, P280, P290, P300 = students in grades 9, 10, 11, 12
    n = sum(num(a[g]) for g in ("P270", "P280", "P290", "P300")); st = a["PL_STABB"].strip() or a["PSTABB"]
    if st in STATES and num(a["P300"]) > 0 and n >= MIN:
        add(st, [a["PPIN"], school(a["PINST"]), title(a["PL_CIT"].strip() or a["PCITY"]), (a["PL_ZIP"].strip() or a["PZIP"])[:5].zfill(5), title(a["PCNTNM"]), round(float(a["LATITUDE24"] or 0), 4), round(float(a["LONGITUDE24"] or 0), 4), n, "private"])

os.makedirs("data/schools", exist_ok=True); index = {}
for st in sorted(out):
    L = sorted(out[st].values(), key=lambda r: r[1].lower())
    with open(f"data/schools/{st}.json", "w") as f: f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in L) + "\n]\n")
    lat, lon = [r[5] for r in L], [r[6] for r in L]
    index[st] = dict(n=len(L), public=sum(r[8] == "public" for r in L), box=[min(lat), min(lon), max(lat), max(lon)])
total = sum(v["n"] for v in index.values()); pub = sum(v["public"] for v in index.values())
assert len(index) == 51 and total > 15000, (len(index), total)
json.dump(dict(total=total, public=pub, private=total - pub, states=index), open("data/schools/index.json", "w"), separators=(",", ":"))
print("TOTAL", total, "public", pub, "private", total - pub, "states", len(index), dropped)
