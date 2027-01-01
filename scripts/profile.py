"""Render a self-contained README card. Run from the repository root."""
import base64, concurrent.futures, datetime, json, os, random, time
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

OWNER = "Badmunda05"
API = "https://github-stats-eosin-one.vercel.app/api/"
GH = "https://api.github.com/"
cache = os.getenv("PROFILE_FIXTURES")

def load(url, key, binary=False):
    if cache:
        raw = (Path(cache) / key).read_bytes()
    else:
        headers = {"User-Agent": "Badmunda05-profile"}
        if url.startswith(GH) and os.getenv("GH_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
        for attempt in range(3):
            try:
                with urlopen(Request(url, headers=headers), timeout=35) as response:
                    raw = response.read()
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(4 * (attempt + 1))
    return raw if binary else json.loads(raw)

def card(name):
    return load(API + name + "?username=" + OWNER + "&format=json", name + ".json")

def project(repo):
    name = repo["name"]
    return load(GH + "repos/" + OWNER + "/" + name, "gh-" + name)

with concurrent.futures.ThreadPoolExecutor(4) as pool:
    stats, langs, activity, pins = pool.map(card, ["stats","langstack","streak","pinned"])
    repos = load(GH + "users/" + OWNER + "/repos?per_page=100&type=owner", "repos")
    projects = {p["full_name"].lower():p for p in pool.map(project, repos)}
if stats["login"] != OWNER or not langs.get("bytes") or len(projects) != stats["publicRepos"]:
    raise ValueError("Incomplete data, keeping previous card")
avatar = load(f'https://avatars.githubusercontent.com/u/{int(stats["id"])}?s=200', "avatar", True)
mime = "jpeg" if avatar.startswith(b"\xff\xd8") else "png"
if mime == "png" and not avatar.startswith(b"\x89PNG"):
    raise ValueError("Unsupported avatar")
stats["watchers"] = sum(p["subscribers_count"] for p in projects.values())
selected = [projects[p["fullName"].lower()] for p in pins["pinned"] if p["fullName"].lower() in projects][:4]
if not selected:
    raise ValueError("No public pins returned")
height = 960 + 123 * ((len(selected)+1)//2)
out = [f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="840" height="{height}" viewBox="0 0 840 {height}" role="img" aria-labelledby="title">
<title id="title">Badmunda05 · Public GitHub activity through {activity["through"]}</title>
<defs>
<linearGradient id="bg" x2=".9" y2="1"><stop stop-color="#19172e"/><stop offset=".55" stop-color="#100f20"/><stop offset="1" stop-color="#18132c"/></linearGradient>
<linearGradient id="edge"><stop stop-color="#73d9ff"/><stop offset=".5" stop-color="#9974fc"/><stop offset="1" stop-color="#f3a4e5"/></linearGradient>
<radialGradient id="sky" cx=".82" cy=".84" r=".76"><stop stop-color="#ff9cc3"/><stop offset=".32" stop-color="#7544c4"/><stop offset=".7" stop-color="#302256"/><stop offset="1" stop-color="#19172e"/></radialGradient>
<linearGradient id="moon" x2="0" y2="1"><stop stop-color="#fff9ec"/><stop offset="1" stop-color="#f5b1e9"/></linearGradient>
<clipPath id="face"><circle cx="99" cy="106" r="60"/></clipPath>
<clipPath id="frame"><rect width="840" height="{height}" rx="26"/></clipPath>
<clipPath id="bar"><rect x="36" y="557" width="768" height="16" rx="8"/></clipPath>
<style>text{{font-family:Inter,'Segoe UI',Arial,sans-serif}}.tw{{animation:twinkle 4s ease-in-out infinite alternate}}@keyframes twinkle{{to{{opacity:.32}}}}@media(prefers-reduced-motion:reduce){{.tw{{animation:none}}}}</style></defs>
<g clip-path="url(#frame)"><rect width="840" height="{height}" fill="url(#bg)"/><rect width="840" height="208" fill="url(#sky)"/>
<circle cx="683" cy="109" r="73" fill="#ffd9ff" opacity=".1"/><circle cx="683" cy="109" r="56" fill="url(#moon)"/>''']
add = out.append
white, muted, purple = "#faf7ff", "#bcb8d6", "#c8a6ff"
def text(x,y,value,size=18,color=white,weight=500,anchor="start",spacing=0):
    add(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{spacing}">{escape(str(value))}</text>')
def rect(x,y,w,h,c,r=0):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
def heading(y,title):
    rect(36,y-14,4,16,"url(#edge)",2)
    text(51,y,title,15,purple,700,spacing=2)
    start = 70 + len(title)*12
    rect(start,y-6,804-start,1,"#393354")

rng = random.Random(5)
for i in range(84):
    x,y = rng.randrange(840),rng.randrange(150)
    if x<550 and y>26: continue
    add(f'<circle cx="{x}" cy="{y}" r="{rng.choice([.55,1,1.4])}" fill="white" opacity=".52"/>')
for x,y in [(564,55),(775,36),(432,22),(611,87),(172,28)]:
    add(f'<path class="tw" transform="translate({x} {y})" d="M0 -9L2 -2 8 0 2 2 0 9 -2 2 -8 0 -2 -2Z" fill="#fff"/>')
for color,d in [("#6946a3","390 208 533 129 567 147 604 119 642 146 715 104 731 111 783 75 840 108"),
                ("#432b72","354 208 527 157 570 174 633 131 698 159 749 126 784 142 840 101"),
                ("#2c2051","293 208 512 169 561 185 621 152 654 174 779 123 840 151"),
                ("#19172e","0 185 310 199 477 188 530 196 608 178 646 190 725 165 762 173 840 141")]:
    add(f'<path fill="{color}" d="M{d} V208H0Z"/>')
add(f'<circle cx="99" cy="106" r="66" fill="#171329" stroke="url(#edge)" stroke-width="3"/><image x="39" y="46" width="120" height="120" clip-path="url(#face)" xlink:href="data:image/{mime};base64,{base64.b64encode(avatar).decode()}"/>')
text(192,65,"PBX STUDIO   /   INDIA",14,purple,700,spacing=2)
text(190,113,OWNER,42,white,750,spacing=-1)
text(192,148,"Telegram bots  ·  Web apps  ·  APIs",19,"#e3dafd")
heading(244,"GITHUB STATS")
fields = [("publicRepos","Public repos"),("stars","Stars"),("forks","Forks"),("commits","Indexed commits"),("prs","Pull requests"),("issues","Issues opened"),("reviews","PRs reviewed"),("followers","Followers"),("following","Following"),("gists","Public gists"),("watchers","Watchers"),("originals","Original repos")]
icons = ["M4 19V5Q4 3 6 3H19V21H6Q2 19 6 17H19M9 7H14","M12 2L15 9 22 10 17 15 18 22 12 18 6 22 7 15 2 10 9 9Z","M5 7V10L12 14 19 10V7M12 14V17M3 5a2 2 0 1 0 4 0a2 2 0 1 0-4 0M17 5a2 2 0 1 0 4 0a2 2 0 1 0-4 0M10 19a2 2 0 1 0 4 0a2 2 0 1 0-4 0","M1 12H7M17 12H23M7 12a5 5 0 1 0 10 0a5 5 0 1 0-10 0","M5 3V21M13 6H18V20M15 3L12 6 15 9","M2 12a10 10 0 1 0 20 0a10 10 0 1 0-20 0M12 9V14M12 17V17.2","M3 12L9 18 21 5","M3 21Q3 10 16 15L18 21M6 7a4 4 0 1 0 8 0a4 4 0 1 0-8 0M17 9H23M20 6V12","M3 21Q3 10 16 15L18 21M6 7a4 4 0 1 0 8 0a4 4 0 1 0-8 0M17 9L19 11 23 6","M8 6L2 12 8 18M16 6L22 12 16 18","M1 12Q12 -2 23 12Q12 26 1 12M9 12a3 3 0 1 0 6 0a3 3 0 1 0-6 0","M2 5H9L12 8H22V20H2Z"]
for i,(key,label) in enumerate(fields):
    x,y=36+i%2*405,285+i//2*39
    add(f'<path d="{icons[i]}" transform="translate({x} {y-17}) scale(.86)" fill="none" stroke="{purple if i%2 else "#91bfff"}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    text(x+34,y,label,19,muted)
    text(x+362,y,format(stats[key],","),21,white,700,"end")
    if i<10: rect(x,y+12,362,1,"#2a263f")
heading(536,"TOP LANGUAGES")
colors=["#ad89ff","#63ccff","#ff98bc","#55e0c2","#ffc477","#92a1ce"]
rows=langs["languages"]
total=sum(n for _,n in rows)
if len(rows)>6: rows=rows[:5]+[("Other",sum(n for _,n in rows[5:]))]
offset=36
for i,(name,n) in enumerate(rows):
    w=768*n/total
    add(f'<g clip-path="url(#bar)">')
    rect(offset,557,w,16,colors[i])
    add('</g>')
    offset+=w
    x,y=36+i%3*262,608+i//3*32
    rect(x,y-12,12,12,colors[i],6)
    text(x+21,y,name,18)
    text(x+222,y,f'{100*n/total:.1f}%',18,muted,600,"end")
heading(688,"STREAK & ACTIVITY")
for i,(key,label) in enumerate([("current","Current streak"),("longest","Longest streak"),("total","Contributions")]):
    x=36+260*i
    rect(x,707,248,89,"#26203e",16)
    n=activity[key]
    text(x+124,744,str(n)+("" if i==2 else " day" if n==1 else " days"),27,colors[i],700,"middle")
    text(x+124,775,label,17,muted,500,"middle")
days=activity["days"]
start=(datetime.date.fromisoformat(days[0]["date"]).weekday()+1)%7
for i,day in enumerate(days,start):
    rect(36+i//7*14.4,816+i%7*12,11.7,9.5,["#2a2541","#50367f","#8251c2","#ae83fc","#dfc8ff"][day["level"]],2)
heading(939,"PINNED REPOS")
notes={"ShizuMusic":"Telegram voice chat music bot","NoxBeats":"C++20 music bot for Telegram","nextgram":"Rich messages and interactive widgets","cppgram":"Telegram SDK for C++20"}
for i,p in enumerate(selected):
    x,y=36+390*(i%2),958+i//2*123
    rect(x,y,378,110,"#393052",16)
    rect(x+1,y+1,376,108,"#211c37",15)
    name=p["name"]
    text(x+18,y+31,name[:21],21,white,700)
    text(x+18,y+59,notes.get(name,(p["description"] or "")[:34]),16,muted)
    rect(x+18,y+79,11,11,"#63ccff" if p["language"]=="Python" else "#ad89ff",6)
    text(x+37,y+90,p["language"] or "Other",16)
    text(x+356,y+90,"★  "+str(p["stargazers_count"]),17,"#ffd08f",600,"end")
add(f'</g><rect x="1.5" y="1.5" width="837" height="{height-3}" rx="25" fill="none" stroke="url(#edge)" stroke-width="3"/></svg>')
Path("assets/overview.svg").write_text("\n".join(out)+"\n")
