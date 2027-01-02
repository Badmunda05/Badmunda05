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
    stats, langs, activity = pool.map(card, ["stats","langstack","streak"])
    repos = load(GH + "users/" + OWNER + "/repos?per_page=100&type=owner", "repos")
    projects = {p["full_name"].lower():p for p in pool.map(project, repos)}
if stats["login"] != OWNER or not langs.get("bytes") or len(projects) != stats["publicRepos"]:
    raise ValueError("Incomplete data, keeping previous card")
avatar = load(f'https://avatars.githubusercontent.com/u/{int(stats["id"])}?s=200', "avatar", True)
mime = "jpeg" if avatar.startswith(b"\xff\xd8") else "png"
if mime == "png" and not avatar.startswith(b"\x89PNG"):
    raise ValueError("Unsupported avatar")
stats["watchers"] = sum(p["subscribers_count"] for p in projects.values())
from math import sin, cos, pi
white,muted,violet,cyan,pink,gold = "#faf6ff","#c9c4e3","#c6a2ff","#6feaff","#ff94cf","#ffd487"
out = []
add = out.append
def start(title,h):
    out.clear()
    add(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="800" height="{h}" viewBox="0 0 800 {h}" role="img">
<title>{escape(title)}</title>
<defs>
<linearGradient id="bg" x2="1" y2=".6"><stop stop-color="#26193d"/><stop offset=".5" stop-color="#141326"/><stop offset="1" stop-color="#191a35"/></linearGradient>
<linearGradient id="neon"><stop stop-color="#fc92cd"/><stop offset=".45" stop-color="#b783ff"/><stop offset="1" stop-color="#51e9ff"/></linearGradient>
<linearGradient id="steel" x2="0" y2="1"><stop stop-color="white"/><stop offset=".6" stop-color="#f5ecff"/><stop offset="1" stop-color="#be93ff"/></linearGradient>
<radialGradient id="haze"><stop stop-color="#884cef" stop-opacity=".42"/><stop offset="1" stop-color="#8749de" stop-opacity="0"/></radialGradient>
<radialGradient id="sky" cx=".81" cy=".85" r=".87"><stop stop-color="#ff8ab8"/><stop offset=".31" stop-color="#782bb3"/><stop offset=".68" stop-color="#321e67"/><stop offset="1" stop-color="#111124"/></radialGradient>
<clipPath id="face"><circle cx="643" cy="152" r="96"/></clipPath>
<clipPath id="top"><rect width="800" height="342" rx="28"/></clipPath>
<style>text{{font-family:"Segoe UI",Arial,sans-serif}}.code{{font-family:"DejaVu Sans Mono",monospace}}.turn{{transform-origin:643px 152px;animation:spin 28s linear infinite}}.pulse{{animation:pulse 2.8s ease-in-out infinite alternate}}@keyframes spin{{to{{transform:rotate(360deg)}}}}@keyframes pulse{{to{{opacity:.28}}}}@media(prefers-reduced-motion:reduce){{.turn,.pulse{{animation:none}}}}</style>
</defs>''')
def save(name):
    Path('assets/'+name+'.svg').write_text('\n'.join(out+['</svg>','']))
def txt(x,y,s,size=20,c=white,w=500,anchor='start',extra=''):
    add(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{w}" text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')
def mid(x,y,s,size=20,c=white,w=600):
    txt(x,y,s,size,c,w,'middle')
def box(x,y,w,h,c,r=0,stroke="none"):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{stroke}"/>')
def dot(x,y,r,c,extra=""):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" {extra}/>')
def path(d,c,extra=''):
    add(f'<path d="{d}" fill="{c}" {extra}/>')
def panel(y,h,title,n):
    box(1,y+1,798,h-2,"url(#bg)",26,"#574170")
    box(31,y+31,6,28,"url(#neon)",3)
    txt(52,y+55,title,29,white,700)
    txt(762,y+52,n,17,violet,600,'end','class="code" letter-spacing="2"')
def spark(x,y,r):
    path('M0 -10Q1 -1 8 0Q1 1 0 10Q-1 1 -8 0Q-1 -1 0 -10',white,f'class="pulse" transform="translate({x} {y}) scale({r})"')

start("Bad Munda · Punjab · Pbx Studio",1050)
add('<g clip-path="url(#top)">')
box(0,0,800,342,'url(#sky)')
rng=random.Random(12)
for i in range(130):
    x,y=rng.randrange(800),rng.randrange(265)
    if x>500 or y<37 or y>222:
        dot(x,y,rng.choice([.7,1,1.4]),"#ddcaff")
for x,y in [(405,43),(471,129),(49,252),(751,50),(502,215),(272,21)]:
    spark(x,y,.95)
# Two layers of rooftops and neon windows.
for layer in range(2):
    x=0
    while x<800:
        w=rng.randrange(16,57)
        y=335-rng.randrange(17,58+int(x*.062))+layer*28
        c=['#29164f','#100f25'][layer]
        box(x,y,w,344-y,c)
        if rng.random()<.55:
            box(x+5,y-8,w/2,9,c)
            box(x+9,y-21,2,18,c)
            dot(x+10,y-21,1.6,pink)
        for j in range(5,w-3,8):
            for k in range(y+6,340,9):
                if rng.random()<.31:
                    box(x+j,k,3,4,rng.choice(["#794fbb","#fa8abc","#628ac7"]))
        x+=w-1
add('</g>')
dot(643,152,119,'#121125','opacity=".75"')
dot(643,152,115,'none','stroke="url(#neon)" stroke-width="4" stroke-dasharray="180 22 6 18" class="turn"')
dot(643,152,104,'none','stroke="#fff" stroke-width="1.5"')
add(f'<image x="547" y="56" width="192" height="192" clip-path="url(#face)" xlink:href="data:image/{mime};base64,{base64.b64encode(avatar).decode()}"/>')
dot(724,221,16,"#15122a")
dot(724,221,10,"#6bf0cf")
txt(36,63,"Pbx Studio",19,cyan,700,extra='letter-spacing="5"')
txt(34,146,"Bad Munda",77,"url(#steel)",800,extra='letter-spacing="-3"')
txt(38,190,"@Badmunda05",26,violet,600,extra='class="code"')
txt(39,232,"Telegram bots  /  APIs  /  Web apps",23)
panel(358,328,"About me","01")
for i,(k,v) in enumerate([("Name","Bad Munda"),("Age","20"),("Location","Punjab, India"),("Education","Kindergarten"),("I build","Telegram bots, C++ libraries and web apps.")]):
    y=463+45*i
    txt(37,y,k,22,violet,600)
    txt(195,y,v,23,white,600)
# Tiny pixel cat with a headset and a terminal.
cat=["  **         **  ","  *f*       *f*  ","  *ff*******ff*  "," **fffffffffff** ","*b*fffffffffff*b*","*b*ffccfffccff*b*","*b*ffccfffccff*b*"," **fffffpfffff** ","  *fff*****fff*  ","   ***********   "]
for j,row in enumerate(cat):
    for i,ch in enumerate(row):
        if ch!=' ':box(541+i*11,435+j*11,11,11,{'*':'#a084de','f':'#211a38','b':pink,'c':cyan,'p':pink}[ch])
box(533,537,203,63,"#423567",10,"#ae94ea")
mid(634,579,">_",32,cyan)
box(520,598,229,7,violet,3)
panel(702,348,"GitHub stats","02")
fields=[("publicRepos","Public repos"),("stars","Stars"),("forks","Forks"),("commits","Indexed commits"),("followers","Followers"),("following","Following"),("prs","Pull requests"),("issues","Issues opened"),("reviews","PRs reviewed"),("gists","Public gists"),("watchers","Watchers"),("originals","Original repos")]
icons = ["M4 19V5Q4 3 6 3H19V21H6Q2 19 6 17H19M9 7H14","M12 2L15 9 22 10 17 15 18 22 12 18 6 22 7 15 2 10 9 9Z","M5 7V10L12 14 19 10V7M12 14V17M3 5a2 2 0 1 0 4 0a2 2 0 1 0-4 0M17 5a2 2 0 1 0 4 0a2 2 0 1 0-4 0M10 19a2 2 0 1 0 4 0a2 2 0 1 0-4 0","M1 12H7M17 12H23M7 12a5 5 0 1 0 10 0a5 5 0 1 0-10 0","M5 3V21M13 6H18V20M15 3L12 6 15 9","M2 12a10 10 0 1 0 20 0a10 10 0 1 0-20 0M12 9V14M12 17V17.2","M3 12L9 18 21 5","M3 21Q3 10 16 15L18 21M6 7a4 4 0 1 0 8 0a4 4 0 1 0-8 0M17 9H23M20 6V12","M3 21Q3 10 16 15L18 21M6 7a4 4 0 1 0 8 0a4 4 0 1 0-8 0M17 9L19 11 23 6","M8 6L2 12 8 18M16 6L22 12 16 18","M1 12Q12 -2 23 12Q12 26 1 12M9 12a3 3 0 1 0 6 0a3 3 0 1 0-6 0","M2 5H9L12 8H22V20H2Z"]
for i,(key,label) in enumerate(fields):
    x,y=35+i%2*383,805+i//2*42
    add(f'<path d="{icons[(0,1,2,3,7,8,4,5,6,9,10,11)[i]]}" transform="translate({x} {y-19})" fill="none" stroke="{cyan if i%2 else violet}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    txt(x+38,y,label,21,muted)
    txt(x+344,y,format(stats[key],",") if stats.get(key) is not None else "—",23,white,700,'end')
    if i<10:box(x,y+13,344,1,"#3b3151")
save("overview")

start("Languages, contribution activity and milestones",1484)
panel(0,388,"Most used languages","04")
rows=langs["languages"]
total=sum(v for _,v in rows)
if len(rows)>6:
    rows=rows[:5]+[("Other",sum(v for _,v in rows[5:]))]
colors=[violet,cyan,pink,"#50e8b0",gold,"#937cff"]
dot(176,222,162,"url(#haze)")
fraction=0
for i,(name,value) in enumerate(rows):
    pct=value/total
    y=113+i*46
    dot(176,222,112,"none",f'stroke="{colors[i]}" stroke-width="24" pathLength="100" stroke-dasharray="{max(0,pct*100-.28):.3f} 100" stroke-dashoffset="{-fraction*100:.3f}" transform="rotate(-90 176 222)"')
    fraction+=pct
    dot(352,y-7,6,colors[i])
    txt(371,y,name,21,white,600)
    box(482,y-17,177,13,"#3b3355",6)
    box(482,y-17,max(3,177*pct),13,colors[i],6)
    txt(762,y,f"{pct:.1%}",21,colors[i],600,"end")
mid(176,195,rows[0][0],25)
mid(176,244,f"{rows[0][1]/total:.1%}",39,violet,700)
mid(176,273,"of code bytes",17,muted)

panel(404,377,"Contribution activity","05")
days=activity["days"]
start_day=(datetime.date.fromisoformat(days[0]["date"]).weekday()+1)%7
weeks=[0]*((len(days)+start_day+6)//7)
for i,day in enumerate(days,start_day):
    weeks[i//7]+=day["count"]
    box(round(34+(i//7)*13.85,2),615+i%7*15,11.3,12,["#362b50","#5c3a93","#9752da","#c27aff","#ffacdf"][day["level"]],2.5)
points=[(34+i*731/(len(weeks)-1),593-v*74/max(1,max(weeks))) for i,v in enumerate(weeks)]
d="M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in points)
path(d+"V601H34Z","#a668fe",'opacity=".15"')
path(d,"none",'stroke="url(#neon)" stroke-width="4" stroke-linejoin="round"')
txt(35,501,f'{activity["total"]:,} contributions',22,cyan,700)
txt(765,501,f'{activity["active"]} active days',22,muted,600,"end")
txt(35,752,days[0]["date"]+"   —   "+activity["through"],18,muted)
txt(766,752,"Weekly totals  /  Daily activity",17,muted,500,"end")

panel(797,288,"Contribution streak","06")
dot(400,954,133,"url(#haze)")
for i in range(48):
    a=i*pi/24
    dot(round(400+100*cos(a),2),round(954+100*sin(a),2),2.4,violet)
dot(400,954,85,"none",'stroke="url(#neon)" stroke-width="8"')
mid(400,965,activity["current"],55,white,800)
mid(400,995,"DAY STREAK",16,cyan,700)
for x,value,label,color in [(158,activity["longest"],"Longest streak",pink),(642,sum(d["count"] for d in days[-7:]),"Last 7 days",cyan)]:
    box(x-116,898,232,117,"#27203d",20,"#504567")
    mid(x,948,str(value)+(" days" if x==158 else ""),32,color,700)
    mid(x,986,label,21,muted)

panel(1101,383,"Trophy case","07")
for i,(key,label,icon,goal) in enumerate([("stars","Stars",1,100),("commits","Indexed commits",3,2000),("forks","Forks",2,200),("followers","Followers",7,25),("publicRepos","Public repos",0,20),("prs","Pull requests",4,10)]):
    x=155+i%3*245
    y=1180+i//3*144
    c=[gold,cyan,pink,violet,"#67e3ba","#ffa985"][i]
    box(x-116,y,232,132,"#27213e",18,"#493b62")
    dot(x-67,y+52,31,c,'opacity=".13"')
    dot(x-67,y+52,25,"none",f'stroke="{c}" stroke-width="2"')
    add(f'<path d="{icons[icon]}" transform="translate({x-81} {y+38}) scale(1.16)" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    v=stats.get(key)
    mid(x+32,y+64,f"{v:,}" if v is not None else "—",33,c,700)
    mid(x,y+102,label,19,white)
    box(x-80,y+116,160,4,"#443953",2)
    box(x-80,y+116,min(160,(v or 0)/goal*160),4,c,2)
save("activity")
