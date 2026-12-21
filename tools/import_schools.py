"""Builds data/schools/<STATE>.json and index.json: every US high school we can place on a map.

Sources, both free and in the public domain, from the National Center for Education Statistics:
  public schools   Common Core of Data, 2021-22 (the newest year on their map server)
  private schools  Private School Survey, 2023-24, plus schools that skipped it but answered in 2021-22 or 2019-20
Kept: open schools with a 12th grade and at least 20 students in grades 9-12.
Left out: fully online, alternative and special education schools.
Each school: [id, name, city, zip, county, latitude, longitude, students in 9-12, "public"/"private", street, website]
(street and website are "" when the list does not have them)
"""
import csv, io, json, os, re, time, urllib.parse, urllib.request, zipfile
PUB = "https://nces.ed.gov/opengis/rest/services/K12_School_Locations/EDGE_ADMINDATA_PUBLICSCH_2122/MapServer/0/query?"
PSS = [(y, f"https://nces.ed.gov/surveys/pss/zip/pss{y}_pu_csv.zip") for y in ("2324", "2122", "1920")]   # newest first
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
        s = re.sub(r"\b(St|Mary|Margaret|Joseph|John|Paul|Michael|Andrew|Mark|Luke|Thomas|Anne|Peter|James|George|Stephen|Timothy|Patrick|Anthony|Catherine|Elizabeth|Francis|Bishop|Boy|Girl|Women|Men|Children) S\b", r"\1's", s)
        s = re.sub(r"\bJserra\b", "JSerra", s)
        s = s[:1].upper() + s[1:]
    return s
def street(v):
    v = str(v or "").strip()
    return title(v) if v and v.lower() not in ("none", "n/a") and not v.lower().startswith(("po box", "p.o.", "p o box")) else ""
def site(v):
    v = str(v or "").strip().rstrip("/")
    return v if re.match(r"^(https?://)?[\w.-]+\.[a-z]{2,}(/\S*)?$", v, re.I) else ""
def school(s):
    s = re.sub(r"\b(H\.?\s?S\.?|Hs|High Sch|Sr High|Senior High)$", lambda m: "Senior High School" if m.group(0).lower().startswith(("sr", "senior")) else "High School", title(s))
    return s + " School" if re.search(r"\bHigh$", s) else s

out, dropped = {}, {"no location": 0, "duplicate": 0}
def add(st, row, older=False):
    # An older survey may list a school under a former name or number: same spot, same ZIP = same school.
    if older and any(r[3] == row[3] and abs(r[5] - row[5]) < .002 and abs(r[6] - row[6]) < .002 for r in out.get(st, {}).values()): dropped["duplicate"] += 1; return
    if not (17 < row[5] < 72 and -180 < row[6] < -65): dropped["no location"] += 1; return
    key = (re.sub(r"[^a-z]", "", row[1].lower()), row[3])
    group = out.setdefault(st, {})
    if key in group: dropped["duplicate"] += 1
    if key not in group or group[key][7] < row[7]: group[key] = row

seen = 0; offset = 0
fields = "*"   # every field, so the street address and website come along when the layer has them
while True:
    d = json.loads(get(PUB + urllib.parse.urlencode(dict(where="G12 > 0", outFields=fields, returnGeometry="false", orderByFields="OBJECTID", resultOffset=offset, resultRecordCount=2000, f="json"))))
    if "features" not in d: raise SystemExit("unexpected answer: " + json.dumps(d)[:300])
    for a in (f["attributes"] for f in d["features"]):
        seen += 1
        n = sum(num(a[g]) for g in ("G09", "G10", "G11", "G12"))
        if a["LSTATE"] in STATES and str(a["STATUS"]) in "13458" and a["VIRTUAL"] != "Full Virtual" and a["SCHOOL_TYPE_TEXT"] in ("Regular school", "Career and Technical School") and n >= MIN:
            add(a["LSTATE"], [a["NCESSCH"], school(a["SCH_NAME"]), title(a["LCITY"]), str(a["LZIP"])[:5].zfill(5), re.sub(r" (County|Parish|Borough|Census Area|Municipality)$", "", a["NMCNTY"] or ""), round(a["LATCOD"] or 0, 4), round(a["LONCOD"] or 0, 4), n, "public", street(a.get("LSTREET1")), site(a.get("WEBSITE"))])
    offset += len(d["features"])
    if len(d["features"]) < 2000 and not d.get("exceededTransferLimit"): break
print("public schools with a 12th grade:", seen)

ids = set()
for year, url in PSS:
    z = zipfile.ZipFile(io.BytesIO(get(url))); yy = year[2:]; added = 0
    rows = [{k.upper(): v for k, v in r.items() if k} for r in csv.DictReader(io.StringIO(z.read([n for n in z.namelist() if n.lower().endswith(".csv")][0]).decode("latin-1")))]
    for a in rows:   # P270, P280, P290, P300 = students in grades 9, 10, 11, 12
        if a["PPIN"] in ids: continue
        ids.add(a["PPIN"])
        n = sum(num(a[g]) for g in ("P270", "P280", "P290", "P300")); st = a.get("PL_STABB", "").strip() or a["PSTABB"]
        if st in STATES and num(a["P300"]) > 0 and n >= MIN:
            added += 1
            add(st, [a["PPIN"], school(a["PINST"]), title(a.get("PL_CIT", "").strip() or a["PCITY"]), (a.get("PL_ZIP", "").strip() or a["PZIP"])[:5].zfill(5), title(a["PCNTNM"]), round(float(a["LATITUDE" + yy] or 0), 4), round(float(a["LONGITUDE" + yy] or 0), 4), n, "private", street(a.get("PL_ADD") or a.get("PADDRS")), ""], older=year != PSS[0][0])
    print("private survey", year, "rows", len(rows), "high schools added", added)

# Schools that never answered the surveys, added by hand from their public addresses. 0 = enrollment unknown.
for st, row in [
    ("CA", ["X-mater-dei-santa-ana", "Mater Dei High School", "Santa Ana", "92707", "Orange", 33.7267, -117.8831, 0, "private", "1202 W Edinger Ave", "materdei.org"]),
    ("CA", ["X-santa-margarita-catholic", "Santa Margarita Catholic High School", "Rancho Santa Margarita", "92688", "Orange", 33.6428, -117.5822, 0, "private", "22062 Antonio Pkwy", "smhs.org"]),
]: add(st, row)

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
