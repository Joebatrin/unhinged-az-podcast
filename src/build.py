"""Build THE Unhinged AZ Podcast site from src/episodes.json.

The home page holds HOME_SLOTS full episodes: the newest featured large, with no sponsor spot beside it
(Joseph 10/13/2026) and two below it on the preview (Joseph 10/14/2026), then the next three in a row, newest first. When a new episode posts, it takes the feature, everything
shifts down one, and the oldest home episode moves to episodes.html. Every
episode appears on the site exactly once, the Wheel Life rule.

Usage:
  python src/build.py            # write the pages
  python src/build.py --sync     # ask YouTube for new uploads first (needs yt-dlp)
"""

import datetime
import html
import json
import re
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "src" / "episodes.json"
CHANNEL = "https://www.youtube.com/@THEUnhingedAZ"
# SEO switches, 11/8/2026. THE ONE LAUNCH SWITCH: set ON_LAUNCH_DOMAIN = True the day this build replaces the WordPress
# site on unhingedazpodcast.com. Every canonical, og:url, JSON-LD url and sitemap URL follows SITE.
LAUNCH_DOMAIN = "https://unhingedazpodcast.com"
BUILD_DOMAIN = "https://unhinged-az-podcast.vercel.app"
ON_LAUNCH_DOMAIN = False
SITE = LAUNCH_DOMAIN if ON_LAUNCH_DOMAIN else BUILD_DOMAIN
# Images in og tags and JSON-LD load from the Vercel host, which keeps serving after the domain moves.
IMG = BUILD_DOMAIN
# INDEXABLE = False writes robots.txt "Disallow: /" and a noindex meta on every page. The vercel.app build has been
# indexable since 9/29/2026 (no robots.txt, no noindex), so True keeps today's live behavior. The sponsor preview
# (--ads) is never indexable.
INDEXABLE = True
EMAIL = "theunhingedaz@gmail.com"
SOCIAL = [CHANNEL, "https://www.instagram.com/theunhingedazpodcast", "https://www.facebook.com/share/19UPg7Pz9W/"]
BRAND = "THE Unhinged AZ Podcast"
HOME_SLOTS = 4
# Sponsor spots stay off the live site until one is sold (Joseph, 10/9/2026). The layout with every
# spot shown lives on the sponsor preview site, built with: python src/build.py --ads
SHOW_ADS = "--ads" in sys.argv
if SHOW_ADS:
    INDEXABLE = False
PRESENT = '<div class="present"><div class="wrap"><a class="ad ad-strip" href="get-unhinged.html#advertise"><small>Presenting sponsor &middot; spot 6, on every page</small><b>THE Unhinged AZ Podcast is presented by your business</b><span>Advertise on the show</span></a></div></div>'

GUESTS = {
    "physicianmoms": {
        "biz": "Physician Moms",
        "who": "Dr. Sarah Akhunji and Dr. Lisa Stoneking, the doctors behind Physician Moms.",
        "short": "Medical-grade skincare and sunscreen, safe and effective for kids and families.",
        "links": [("Visit Physician Moms", "https://physicianmoms.org"), ("Instagram", "https://www.instagram.com/physicianmoms"), ("Facebook", "https://www.facebook.com/physicianmoms")],
        "story": [
            "Dr. Sarah Akhunji and Dr. Lisa Stoneking are the doctors behind Physician Moms, a skincare brand that makes safe, effective, medical-grade skincare and sunscreen for kids and families.",
            "They talk about what life looks like as doctors and as moms, and what it took to build a brand of their own.",
            "They also share a few unhinged moments along the way.",
        ],
        "helps": ["Shop medical-grade skincare and sunscreen at physicianmoms.org", "Follow Physician Moms on Instagram and Facebook", "Share the episode with a mom who needs a laugh"],
        "quote": "We really wanted something clean.",
    },
    "dent-busters": {
        "biz": "Dent Busters",
        "who": "Justin and Michael, Tucson auto body and paintless dent repair.",
        "short": "Arizona's original paintless dent repair company, serving Tucson since 1990.",
        "links": [("Visit Dent Busters", "https://www.dent-busters.com"), ("Call 520-882-9300", "tel:+15208829300"), ("Instagram", "https://www.instagram.com/dentbustersofaz/"), ("Facebook", "https://www.facebook.com/DentBustersofAz")],
        "story": [
            "Dent Busters has served Tucson since 1990, and Justin and Michael talk about what decades in the auto repair business have taught them about trust, reputation and taking care of customers.",
            "They explain why most people do not realize a dent can often be fixed without sanding or repainting, how paintless dent repair came to Southern Arizona, and what hail damage and insurance claims look like from the shop floor.",
            "They also cover the changes they have seen across Tucson, what separates a great repair from a bad one, and how a locally owned shop stays in business for more than three decades.",
        ],
        "helps": ["Paintless dent repair", "Hail damage", "Minor body and paint", "Collision repair", "Insurance assistance", "2002 N Stone Ave, Tucson, AZ 85705"],
        "quote": "Got a dent or a ding? Who y'all gonna ring?",
    },
    "southern-arizona-book-heroes": {
        "biz": "Southern Arizona Book Heroes",
        "who": "Jennifer Turner-Jones, founder and Executive Director.",
        "short": "Duffel bags of new children's books and plush toys in first responder vehicles across Arizona, so a child in the worst moment of their life has something to hold.",
        "links": [("Visit Book Heroes", "https://soazbookheroes.org"), ("Donate", "https://soazbookheroes.org/support/"), ("Instagram", "https://www.instagram.com/soazbookheroes/"), ("Facebook", "https://www.facebook.com/soazbookheroes")],
        "offer": "<b>93 Wishes</b>: a holiday for 93 children who have been taken from their homes. Gifts are due by the first week of December.",
        "story": [
            "At 13, Jennifer was removed from her family because of abuse and placed in an emergency shelter with nothing but the clothes she was wearing. The shelter had a bookshelf, and she read under the sheet with a flashlight because she did not want to be in her reality.",
            "Today Southern Arizona Book Heroes puts duffel bags of about 40 children's books into first responder vehicles, in 46 sheriff's offices, police departments, Highway Patrol and Department of Corrections units across the state, with a goal of 50. When an officer or deputy is on a car accident or a domestic violence call, a book calms the child down.",
            "For the first two years she kept her story to herself. Then she told it, and last year she delivered bags to the Flagstaff police, the department that took her out of that house nearly 20 years earlier.",
        ],
        "helps": ["Volunteer at events, sort books or fill bags", "Give through the donation page on the website", "93 Wishes, holiday wish lists for 93 children, with workshops November 21 and 22"],
        "quote": "We want them to feel like they are seen and that they do matter.",
    },
    "team-lizzie-bell": {
        "biz": "Team Lizzie Bell",
        "who": "Sheila Chonis, Realtor and connector since 1986.",
        "short": "Gift cards, care bags and resources for Tucson families in the first 72 hours after a child's fragile diagnosis.",
        "links": [("Visit Team Lizzie Bell", "https://www.teamlizziebell.org/"), ("Sheila Chonis", "https://www.sheilachonis.com")],
        "offer": "<b>The Autumn Tea at the Arizona Inn</b>, Sunday, November 8, 2 to 4 PM.",
        "story": [
            "Sheila has sold Tucson real estate for 40 years. A year ago she turned it into a second act as a matchmaker: she interviews agents, lenders and businesses anywhere in the world and hands off a name only when the fit is right.",
            "Team Lizzie Bell began with Mike and Kathy Bell's daughter Lizzie, born in 1994 with a rare blood disease. A bone marrow transplant from a donor in Germany saved her life. Today the nonprofit has two staff members who work with hospital social workers to bridge the gap before other services begin.",
            "The 94 and More program is a recurring gift of $94 a month that keeps the gift cards stocked between events. A blood drive is set for Saturday, January 23, 2027, aimed at first time donors.",
        ],
        "helps": ["Gas and grocery gift cards for families in the hospital", "Care bags for parents who were not ready to stay", "The 94 and More monthly giving program", "The Autumn Tea, Sunday, November 8, 2 to 4 PM at the Arizona Inn", "A blood drive on Saturday, January 23, 2027"],
        "quote": "Once you're a Team Lizzie Bell family, you're always a Team Lizzie Bell family.",
    },
    "prolific-footballers-academy": {
        "biz": "Prolific Footballers Academy",
        "who": "Coaches Jay and Julian, co-founders. Head coaches of the University of Arizona men's club soccer teams.",
        "short": "A Tucson soccer training academy that develops the complete athlete, physically, mentally and spiritually, for players from every club in town.",
        "links": [("Visit Prolific", "https://www.pfaaz.com"), ("Instagram", "https://www.instagram.com/prolific_footballers_academy/")],
        "story": [
            "The name started as a business class assignment at the University of Arizona around 2020. Julian picked the word prolific after Nipsey Hussle, for its meaning of abundance and for the community centers and youth opportunities Hussle was building.",
            "It began as private training in Tucson parks. After COVID, Jay set up the company, the booking app and the website, and the academy grew almost entirely by word of mouth, with athletes now playing at the Division I and Division II level.",
            "Prolific is club neutral, so players from rival Tucson clubs train side by side. Next is a training facility, because Phoenix has several and Tucson has none built for player development.",
        ],
        "helps": ["One on one and small group training", "Camps and clinics", "Game and video analysis", "College recruitment", "Nutrition and athlete development"],
        "quote": "We want to build good human beings.",
    },
    "first-impressions": {
        "biz": "First Impressions",
        "who": "Gayle Petrillo, MBA. Executive and career coach, author, speaker.",
        "short": "Career and confidence coaching, for women 40 and older above all, and for anyone who needs to walk into an interview ready.",
        "links": [("Visit First Impressions", "https://www.firstimpressions1.com"), ("Call (602) 621-0042", "tel:+16026210042")],
        "books": [("Becoming Visible", "https://www.booklocker.com/13819"), ("The Accident", "https://booklocker.com/11593"), ("El Accidente", "https://booklocker.com/11681")],
        "story": [
            "At two and a half, Gayle reached for a cookie and pulled a 40 cup percolator of coffee over herself. Forty percent of her body was burned, and she had a 50/50 chance of surviving.",
            "She spent decades trying to be invisible. She ran large hospital departments and multispecialty medical groups and did ten years of clinical research, and then at 50 she earned her master's degree, got braces, and started First Impressions.",
            "Today she chairs the board of the American Red Cross of Southern Arizona, works with the Arizona Burn Foundation, and tells her story on stages, radio, TV and close to 40 podcasts in the last year.",
        ],
        "helps": ["Interview preparation and career coaching", "Confidence and first impression coaching", "Speaking engagements", "Her memoir Becoming Visible, and The Accident in English and Spanish"],
        "quote": "Share your story, because that's how we heal. That's how we grow.",
    },
    "old-pueblo-painters": {
        "biz": "Old Pueblo Painters LLC",
        "who": "Anthony Rivers, owner. Licensed, bonded and insured.",
        "short": "Residential and commercial painting across Tucson, plus lime wash, Venetian plaster, stucco, drywall and wood repair.",
        "links": [("Visit Old Pueblo Painters", "https://oldpueblopainters.com"), ("Instagram", "https://www.instagram.com/old.pueblo.painters.llc/"), ("Facebook", "https://www.facebook.com/profile.php?id=100085900647459")],
        "offer": "Mention THE Unhinged AZ Podcast for <b>20% off interior painting</b> this fall and winter.",
        "story": [
            "Anthony went into wildland firefighting right out of high school and is in his sixth season. At 19 he came home from fire with some savings, wrote out a list of possible businesses, ran the pros and cons, and chose the one he could start fastest with the best return.",
            "He bought a truck and the equipment, started with small jobs and a small crew of guys he had known for years, and put his cards in almost every Sherwin-Williams in town. Nearly five years later the company is licensed for commercial and residential work and runs almost entirely on word of mouth.",
            "Residential jobs carry a workmanship warranty, and on the high end package he comes back as many times as the warranty needs.",
        ],
        "helps": ["Interior and exterior residential painting", "Commercial storefronts, new builds and warehouses", "Lime wash and Venetian plaster", "Drywall, stucco, wood repair and staining", "Tucson, Oro Valley, Rita Ranch, Green Valley and beyond when the trip makes sense"],
        "quote": "It's hard being poor and it's hard being rich. Choose your hard.",
    },
    "the-forgotten-children": {
        "biz": "The Forgotten Children",
        "who": "Elhadj Ndoye, founder. Banker, musician and author.",
        "short": "A nonprofit that runs a boarding school for orphaned, impoverished and homeless children in M'bour, Senegal, with housing, food and an education.",
        "links": [("Donate", "https://givebutter.com/the-forgotten-children-nje6lx"), ("Get event tickets", "https://www.eventbrite.com/e/the-forgotten-children-15th-annual-event-tickets-1998333443122"), ("Visit the website", "http://theforgottenchildren.org"), ("Read his memoir", "https://a.co/d/0dmXwHIe")],
        "story": [
            "Elhadj moved from Senegal to Tucson in 1995 speaking French and Wolof and not a word of English. He learned it at the University of Arizona, earned his business degree there, and built a career in banking and business development.",
            "Then he founded The Forgotten Children. It runs a boarding school that gives the children housing, food, stability and an education. Everything raised goes to feeding the children and paying the staff who teach them.",
            "He plays the kora, the 21 string West African harp, which a master's son built for him, and he plays bass in a reggae band. His memoir tells his immigration story alongside the children who changed his life.",
        ],
        "helps": ["One time or monthly donations", "Sponsor a child every month", "The 15th annual event, Saturday, October 10, 6:30 to 9:30 PM at the Dunbar Pavilion in Tucson"],
        "quote": "When you get home, just sit down and think about a blessing that you've had today.",
    },
    "trident-bar-and-grill": {
        "biz": "Trident Bar & Grill",
        "who": "Nelson Miller, owner, with partners Jason and Danny.",
        "short": "Tucson's neighborhood bar and grill since August 2001, with more than one location and a wood fired pizza pub, known for big food at a fair price.",
        "links": [("Visit Trident Grill", "https://tridentgrill.com"), ("Instagram", "https://www.instagram.com/tridentbargrill/"), ("Trident Pizza Pub", "https://www.instagram.com/tridentpizzapub/")],
        "story": [
            "Nelson opened Trident in August 2001 while he was still on active duty, a month before 9/11 ended the training trips that brought him to Tucson. For years he sent checks to make payroll until he could get out here himself.",
            "Jason, who holds a culinary degree, and Danny came in, changed the food and hired better people. When they opened the second location, the first was doing more than three times the sales it did when they arrived.",
            "The sauces are made in house, from H1 up to the habanero H3, the chicken tenders are never frozen, and the regulars came five and six days a week through all 25 years. The patios are dog friendly, and every visiting dog gets a Polaroid on the wall.",
        ],
        "helps": ["Food, drinks and happy hour at every location", "Wood fired pizza at Trident Pizza Pub", "Football Sundays, open early with breakfast", "A loyalty program on the tabletop QR code"],
        "quote": "Big quality food, big quantity, and a fair price.",
    },
}

QUOTES = [
    ("Got a dent", "or a ding?", "Dent Busters, Episode 8", "Got a dent or a ding? Who y'all gonna ring?"),
    ("They are seen.", "They do matter.", "Jennifer Turner-Jones, Southern Arizona Book Heroes, Episode 7", "We want them to feel like they are seen and that they do matter."),
    ("Once you're family,", "you're always family.", "Sheila Chonis, Team Lizzie Bell, Episode 6", ""),
    ("We want to build", "good human beings.", "Prolific Footballers Academy, Episode 5", ""),
    ("Choose", "your hard.", "Anthony Rivers, Old Pueblo Painters, Episode 3", "It's hard being poor and it's hard being rich. Choose your hard."),
    ("Share your story.", "That's how we heal.", "Gayle Petrillo, First Impressions, Episode 4", ""),
    ("Think about a blessing", "you've had today.", "Elhadj Ndoye, The Forgotten Children, Episode 2", ""),
    ("Big quality food,", "big quantity, fair price.", "Trident Bar & Grill, Episode 1", ""),
    ("Celebrate", "the small wins.", "Chris Decker, host, Episode 2", ""),
]

NAV = [("index.html", "Home"), ("episodes.html", "Episodes"), ("guests.html", "Guests"), ("about.html", "About")]


def e(s):
    return html.escape(s, quote=True)


def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return d.strftime("%B ") + str(d.day) + d.strftime(", %Y")


def page_url(path):
    return f"{SITE}/{'' if path == 'index.html' else path}"


def ld(*blocks):
    """JSON-LD in one @graph block. json.dumps output is valid JSON by construction; '</' is escaped for the script tag."""
    data = {"@context": "https://schema.org", "@graph": list(blocks)}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"


def crumbs(*trail):
    """BreadcrumbList from (name, path) pairs, home first."""
    items = [("Home", "index.html")] + list(trail)
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": page_url(p)} for i, (n, p) in enumerate(items)]}


def head(title, desc, path, extra="", day=False, image="assets/hero-sign.jpg", og_type="website"):
    robots = "" if INDEXABLE else '<meta name="robots" content="noindex, nofollow">\n'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<link rel="canonical" href="{page_url(path)}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{page_url(path)}">
<meta property="og:image" content="{IMG}/{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{IMG}/{image}">
<meta name="theme-color" content="#0c0608">
<link rel="icon" href="assets/favicon.png">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Barlow:wght@400;500;600;700&family=Graduate&family=Permanent+Marker&display=swap" rel="stylesheet">
<link rel="stylesheet" href="site.css?v=46">
{extra}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="sky" aria-hidden="true"></div>
<header class="top"><div class="wrap">
  <a class="brand" href="index.html" aria-label="THE Unhinged AZ Podcast, home"><img src="assets/logo-sign-sm.jpg" alt="THE Unhinged AZ Podcast neon sign logo" width="73" height="52"><span>THE Unhinged<b>AZ Podcast</b></span></a>
  <div class="lang lang-hdr" data-lang></div>
  <button class="burger" aria-expanded="false" aria-controls="nav" aria-label="Menu">&#9776;</button>
  <nav class="nav" id="nav" aria-label="Main">
    {''.join(f'<a href="{h}"' + (' aria-current="page"' if h == path else '') + f'>{t}</a>' for h, t in NAV)}
    <a class="cta" href="get-unhinged.html"{' aria-current="page"' if path == 'get-unhinged.html' else ''}>Be on the show</a>
  </nav>
</div></header>
<main id="main">
"""


def foot():
    strip = PRESENT if SHOW_ADS else ""
    return f"""{strip}
</main>
<div class="lb" role="dialog" aria-modal="true" aria-label="Episode player"><button class="x" aria-label="Close the player">&#10005;</button><div class="frame"></div><p class="cap"></p></div>
<footer class="foot"><div class="wrap">
  <div class="cols">
    <div>
      <img src="assets/badge.png" alt="THE Unhinged AZ Podcast" width="90" height="90" style="border-radius:50%;margin-bottom:14px">
      <p>Real people. Real stories. No rehearsed answers. The stories behind the small businesses, nonprofits and people of Arizona, told from Tucson.</p>
    </div>
    <div><h4>The show</h4><ul>
      <li><a href="episodes.html">Every episode</a></li><li><a href="guests.html">Guest spotlights</a></li><li><a href="about.html">About the show</a></li>
      <li><a href="{CHANNEL}" target="_blank" rel="noopener">Subscribe on YouTube</a></li></ul></div>
    <div><h4>Get Unhinged</h4><ul>
      <li><a href="get-unhinged.html#guest">Be a guest</a></li><li><a href="get-unhinged.html#nominate">Nominate someone</a></li><li><a href="get-unhinged.html#advertise">Advertise your business</a></li>
      <li><a href="mailto:{EMAIL}">Email the show</a></li></ul></div>
  </div>
  <div class="fine"><span>&copy; 2026 THE Unhinged AZ Podcast. Tucson, Arizona.</span><span><a href="cookies.html">Cookie Policy</a> &middot; <a href="https://expandaisolutions.com" target="_blank" rel="noopener">Site by Expand AI Business Solutions</a></span></div>
</div></footer>
<script src="site.js?v=8" defer></script>
<script src="agent.js?v=1" defer></script>
<script src="cookie-consent.js?v=2" defer></script>
<script src="accessibility-widget.js?v=1" defer></script>
<script src="translate.js?v=1" defer></script>
</body>
</html>
"""


def ep_card(ep, feature=False, newest=False, guest_link=True):
    # On the guests page the card sits inside the guest's own spotlight, so "Meet the guest" would link to itself.
    title = f"Episode {ep['num']}: {ep['title']}"
    meet = f'<a href="guests.html#{ep["slug"]}">Meet the guest</a>' if guest_link else ""
    tag = "New episode" if newest else f"EP {ep['num']:02d}"
    return f"""<article class="ep reveal">
  <button class="thumb" data-play="{ep['id']}" data-title="{e(title)}" aria-label="Play {e(title)}">
    <img src="assets/ep-{ep['id']}.jpg" alt="{e(ep['guest'])} on THE Unhinged AZ Podcast" loading="{'eager' if feature else 'lazy'}" width="1280" height="720">
    <span class="play"><b></b></span><span class="num{' new' if newest else ''}">{tag}</span>
  </button>
  <div class="body">
    <div class="meta">Episode {ep['num']} &middot; {nice_date(ep['date'])} &middot; {ep['minutes']} min</div>
    <h3>{e(ep['business'])}</h3>
    <p>{e(ep['line'])}</p>
    <div class="links"><button data-play="{ep['id']}" data-title="{e(title)}">Watch now</button>{meet}</div>
  </div>
</article>"""


def ep_page(ep):
    """The episode's own page, one per episode, so each episode can rank on its guest and business name."""
    return f"episode-{ep['num']}-{ep['slug']}.html"


HOST = {"@type": "Person", "@id": f"{SITE}/#host", "name": "Chris Decker", "url": page_url("about.html")}


def org():
    return {"@type": "Organization", "@id": f"{SITE}/#org", "name": BRAND, "url": page_url("index.html"),
            "logo": {"@type": "ImageObject", "url": f"{IMG}/assets/badge.png", "width": 180, "height": 180},
            "image": f"{IMG}/assets/hero-sign.jpg", "email": EMAIL, "sameAs": SOCIAL,
            "address": {"@type": "PostalAddress", "addressLocality": "Tucson", "addressRegion": "AZ", "addressCountry": "US"},
            "areaServed": {"@type": "State", "name": "Arizona"}}


def website():
    return {"@type": "WebSite", "@id": f"{SITE}/#website", "name": BRAND, "url": page_url("index.html"),
            "inLanguage": "en-US", "publisher": {"@id": f"{SITE}/#org"}}


def series(eps):
    return {"@type": "PodcastSeries", "@id": f"{SITE}/#podcast", "name": BRAND, "url": page_url("index.html"),
            "description": "Stories of the small businesses, nonprofits and people of Arizona, recorded in Tucson and hosted by Chris Decker.",
            "image": f"{IMG}/assets/hero-sign.jpg", "inLanguage": "en-US", "author": HOST,
            "publisher": {"@id": f"{SITE}/#org"}, "sameAs": [CHANNEL],
            "episode": [{"@type": "PodcastEpisode", "@id": f"{page_url(ep_page(x))}#episode", "url": page_url(ep_page(x)),
                         "name": f"Episode {x['num']}: {x['title']}", "episodeNumber": x["num"], "datePublished": x["date"]} for x in eps]}


def episode_ld(ep):
    g = GUESTS[ep["slug"]]
    about = {"@type": "Organization", "name": g["biz"]}
    site = next((u for t, u in g["links"] if t.startswith("Visit") and u.startswith("http")), None)
    if site:
        about["url"] = site
    return {"@type": "PodcastEpisode", "@id": f"{page_url(ep_page(ep))}#episode", "url": page_url(ep_page(ep)),
            "name": f"Episode {ep['num']}: {ep['title']}", "episodeNumber": ep["num"], "datePublished": ep["date"],
            "description": ep["line"], "image": f"{IMG}/assets/ep-{ep['id']}.jpg", "inLanguage": "en-US",
            "partOfSeries": {"@type": "PodcastSeries", "@id": f"{SITE}/#podcast", "name": BRAND, "url": page_url("index.html")},
            "author": HOST, "about": about,
            "associatedMedia": {"@type": "VideoObject", "name": f"Episode {ep['num']}: {ep['title']}", "description": ep["line"],
                                "uploadDate": ep["date"], "duration": f"PT{ep['minutes']}M",
                                "thumbnailUrl": [f"{IMG}/assets/ep-{ep['id']}.jpg", f"https://i.ytimg.com/vi/{ep['id']}/hqdefault.jpg"],
                                "embedUrl": f"https://www.youtube.com/embed/{ep['id']}", "url": f"https://www.youtube.com/watch?v={ep['id']}"}}


def marquee():
    names = [(g["biz"], s) for s, g in GUESTS.items()]
    names = list(reversed(names))
    row = "".join(f'<a href="guests.html#{s}">{e(n)}</a><span class="dot" aria-hidden="true"></span>' for n, s in names)
    alt = "".join(f'<a href="guests.html#{s}">{e(n)}</a><span class="dot" aria-hidden="true"></span>' for n, s in names[::-1])
    return f"""<section class="marquee" aria-label="Businesses and causes featured on the show" style="padding:34px 0">
  <div class="row">{row}<span aria-hidden="true" style="display:contents">{row}</span></div>
  <div class="row rev" aria-hidden="true">{alt}{alt}</div>
</section>"""


def why():
    text = "How can we give back, or how can we shed light on people like you, on the small businesses in local Arizona?"
    hot = {"give", "back,", "shed", "light", "small", "businesses"}
    words = " ".join(f'<span class="w{" hot" if w in hot else ""}">{e(w)}</span>' for w in text.split())
    return f"""<section class="why day"><div class="wrap">
  <p class="kicker">Why this show exists</p>
  <blockquote>{words}</blockquote>
  <cite>Chris Decker, host</cite>
</div></section>"""


def quotes():
    qs = "".join(f'<div class="q" aria-hidden="true"><p>{e(a)}<em>{e(b)}</em></p><small>{e(c)}</small></div>' for a, b, c, _ in QUOTES)
    dots = "".join(f'<button aria-label="Quote {i+1}"></button>' for i in range(len(QUOTES)))
    loop = f'<div class="q-stage">{qs}</div><div class="q-dots">{dots}</div>'
    if SHOW_ADS:
        # Joseph, 10/14/2026: the quotes are a short loop with open space on either side, so a spot sits on each.
        loop = (f'<div class="q-sides">{ad_side("Heard at the table, left", 9)}<div class="q-mid">{loop}</div>'
                f'{ad_side("Heard at the table, right", 10)}</div>')
    return f"""<section class="quotes day" aria-label="Heard on the show"><div class="wrap">
  <p class="kicker" style="text-align:center">Heard at the table</p>
  {loop}
</div></section>"""


def cause():
    return """<section class="day" data-until="2026-10-11T00:00:00-07:00"><div class="wrap">
  <div class="cause reveal">
    <div>
      <p class="kicker">From Episode 2: The Forgotten Children</p>
      <h2 class="h2">Show up<em>on October 10.</em></h2>
      <p class="lead">The 15th annual event is Saturday, October 10, 6:30 to 9:30 PM at the Dunbar Pavilion in Tucson. Good food, live music, and a school full of children in Senegal who eat every month because people show up.</p>
      <p>Chris pledged on Episode 2 to match donations that come through the podcast before October 10, up to $5,000.</p>
      <div style="display:flex;flex-wrap:wrap;gap:14px;margin-top:22px">
        <a class="btn btn-red" href="https://givebutter.com/the-forgotten-children-nje6lx" target="_blank" rel="noopener">Donate now</a>
        <a class="btn btn-ghost" href="https://www.eventbrite.com/e/the-forgotten-children-15th-annual-event-tickets-1998333443122" target="_blank" rel="noopener">Get event tickets</a>
      </div>
    </div>
    <div>
      <div class="count" data-countdown="2026-10-10T18:30:00-07:00" aria-label="Time until the event">
        <div><b data-d>0</b><span>Days</span></div><div><b data-h>0</b><span>Hours</span></div><div><b data-m>0</b><span>Minutes</span></div>
      </div>
      <p style="margin-top:16px">Can't make it? A one time or monthly gift feeds the children and keeps the school open, and you can sponsor a child every month.</p>
    </div>
  </div>
</div></section>"""


def wishes():
    return """<section class="day" data-until="2026-12-01T00:00:00-07:00"><div class="wrap">
  <div class="cause reveal">
    <div>
      <p class="kicker">From Episode 7: Southern Arizona Book Heroes</p>
      <h2 class="h2">93 Wishes<em>by December.</em></h2>
      <p class="lead">93 children who have been taken from their homes each have a wish list. Southern Arizona Book Heroes is raising the money to give every one of them a holiday, with events through November and workshops on November 21 and 22.</p>
      <p>Gifts are due by the first week of December.</p>
      <div style="display:flex;flex-wrap:wrap;gap:14px;margin-top:22px">
        <a class="btn btn-red" href="https://soazbookheroes.org/support/" target="_blank" rel="noopener">Donate now</a>
        <a class="btn btn-ghost" href="https://soazbookheroes.org" target="_blank" rel="noopener">Visit Book Heroes</a>
      </div>
    </div>
    <div>
      <p>Every book bag holds about 40 new books, so one bag can reach 40 children on the worst day of their lives. Volunteers sort books and fill bags all year.</p>
    </div>
  </div>
</div></section>"""


def tea():
    # The Autumn Tea ended November 8, 2026 and site.js already hides it; leave it out of the build once it has passed so no dead ticket link ships.
    if datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-7))) > datetime.datetime(2026, 11, 8, 16, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=-7))):
        return ""
    return """<section class="day" data-until="2026-11-08T16:00:00-07:00"><div class="wrap">
  <div class="cause reveal">
    <div>
      <p class="kicker">From Episode 6: Team Lizzie Bell</p>
      <h2 class="h2">The Autumn Tea<em>on November 8.</em></h2>
      <p class="lead">Sunday, November 8, 2 to 4 PM at the Arizona Inn in Tucson. An intimate afternoon of tea, champagne and community, limited to 120 guests, at $100 a person.</p>
      <p>Every ticket helps Team Lizzie Bell put gas and grocery gift cards in the hands of families during the first 72 hours after a child's fragile diagnosis.</p>
      <div style="display:flex;flex-wrap:wrap;gap:14px;margin-top:22px">
        <a class="btn btn-red" href="https://john-p-bell-family-foundation.square.site/arizona-inn-autumn-tea" target="_blank" rel="noopener">Get tea tickets</a>
        <a class="btn btn-ghost" href="https://www.teamlizziebell.org/" target="_blank" rel="noopener">Visit Team Lizzie Bell</a>
      </div>
    </div>
    <div>
      <div class="count" data-countdown="2026-11-08T14:00:00-07:00" aria-label="Time until the Autumn Tea">
        <div><b data-d>0</b><span>Days</span></div><div><b data-h>0</b><span>Hours</span></div><div><b data-m>0</b><span>Minutes</span></div>
      </div>
      <p style="margin-top:16px">Can't make it? The 94 and More program is a recurring gift of $94 a month that keeps the gift cards ready whenever a family needs them.</p>
    </div>
  </div>
</div></section>"""


def doors():
    return """<section class="day"><div class="wrap">
  <p class="kicker">Get Unhinged</p>
  <h2 class="h2">Your story<em>belongs here.</em></h2>
  <p class="lead" style="margin-bottom:34px">The show exists to put Arizona's small businesses and nonprofits in front of more people. Pull up a chair, send us someone who should, or put your business in front of the audience.</p>
  <div class="doors">
    <a class="door reveal" href="get-unhinged.html#guest"><span class="air" aria-hidden="true">On air</span><h3>Be a guest</h3><p>Built something in Arizona? Tell Chris the story behind it, what went wrong, what went right, and everything in between.</p><span>Pitch your story</span></a>
    <a class="door reveal" href="get-unhinged.html#nominate"><span class="air" aria-hidden="true">On air</span><h3>Nominate someone</h3><p>Every episode ends with the same question: who should we get Unhinged with next? Give us a name.</p><span>Send a nomination</span></a>
    <a class="door reveal" href="get-unhinged.html#advertise"><span class="air" aria-hidden="true">On air</span><h3>Advertise</h3><p>Put your business in front of people who show up for local. Ask Chris for the current advertising packages.</p><span>Request the packages</span></a>
  </div>
</div></section>"""


def ad_tile(n):
    """A sponsor spot, sold by Chris; until it sells it invites the advertiser."""
    return (f'<a class="ad ad-tile" href="get-unhinged.html#advertise"><small>Sponsor spot {n}</small>'
            f'<b>Your business here</b><span>Advertise on the show</span></a>')


def ad_banner(label, n):
    return (f'<a class="ad ad-banner" href="get-unhinged.html#advertise"><small>{label} &middot; spot {n}</small>'
            f'<b>Your business here</b><span>Advertise on the show</span></a>')


def ad_side(label, n):
    # Joseph, 10/14/2026: the narrow side spots put the spot number on its own line, so no dot hangs at a line end.
    return (f'<a class="ad ad-side" href="get-unhinged.html#advertise"><small>{label}<br>Spot {n}</small>'
            f'<b>Your business here</b><span>Advertise on the show</span></a>')


def feature_block(ep):
    title = f"Episode {ep['num']}: {ep['title']}"
    return f"""<div class="ep feat reveal">
  <button class="thumb" data-play="{ep['id']}" data-title="{e(title)}" aria-label="Play {e(title)}">
    <img src="assets/ep-{ep['id']}.jpg" alt="{e(ep['guest'])} on THE Unhinged AZ Podcast" loading="eager" width="1280" height="720">
    <span class="play"><b></b></span><span class="num new">New episode</span>
  </button>
  <div class="feat-cap"><div><div class="meta">Episode {ep['num']} &middot; {nice_date(ep['date'])} &middot; {ep['minutes']} min</div><h3>{e(ep['business'])}</h3><p>{e(ep['line'])}</p></div>
  <div class="links"><button data-play="{ep['id']}" data-title="{e(title)}">Watch now</button><a href="guests.html#{ep['slug']}">Meet the guest</a></div></div>
</div>"""


def build_home(eps):
    home = eps[:HOME_SLOTS]
    newest = home[0]
    more = "".join(ep_card(x) for x in home[1:])
    # Joseph, 10/13/2026 (#37 A2): never an ad beside the featured episode. The guest is the feature, and
    # the sponsor spots sit in the breaks between sections instead.
    feat_row = f'<div class="feat-solo">{feature_block(newest)}</div>'
    # Joseph, 10/14/2026: two spots sit in the break between the feature and the next three episodes.
    under_feat = (f'<section class="adsec"><div class="wrap"><div class="ad-pair">{ad_banner("Home page, below the new episode", 7)}'
                  f'{ad_banner("Home page, below the new episode", 8)}</div></div></section>') if SHOW_ADS else ""
    body = f"""
<section class="hero" aria-label="THE Unhinged AZ Podcast">
  <div class="stage">
    <picture><source type="image/webp" srcset="assets/sign.webp"><img src="assets/sign.png" alt="THE Unhinged AZ Podcast neon sign" width="1200" height="794" fetchpriority="high"></picture>
    <div class="halo" aria-hidden="true"></div>
  </div>
  <div class="copy">
    <a class="onair" href="#latest" data-play="{newest['id']}" data-title="{e('Episode ' + str(newest['num']) + ': ' + newest['title'])}"><i aria-hidden="true"></i>New: Episode {newest['num']}, {e(newest['business'])}</a>
    <h1><span>Real people.</span><span>Real stories.</span><span class="r">No rehearsed answers.</span></h1>
    <p class="sub"><span>The stories behind Arizona's small businesses, nonprofits and the people who build them.</span><span>No polished corporate answers. No boring business talk.</span></p>
    <div class="actions"><a class="btn btn-red" href="#latest">Watch the episodes</a><a class="btn btn-ghost" href="get-unhinged.html">Be on the show</a></div>
  </div>
</section>
{marquee()}
<section id="latest"><div class="wrap">
  <div class="section-head"><div><p class="kicker">New episode</p><h2 class="h2" style="margin:0;white-space:nowrap;color:var(--red);text-shadow:var(--glow-red)">Pull up a chair.</h2></div>
  <a class="btn btn-ghost" href="episodes.html">Every episode</a></div>
  {feat_row}
</div></section>
{under_feat}
<section id="more"><div class="wrap">
  <div class="ep-row">{more}</div>
</div></section>
{why()}
{('<section class="adsec"><div class="wrap">' + ad_banner("Home page banner", 1) + '</div></section>') if SHOW_ADS else ""}
<section class="day"><div class="wrap">
  <div class="section-head"><div><p class="kicker">Guest spotlights</p><h2 class="h2" style="margin:0">Go see<em>them in person.</em></h2></div>
  <a class="btn btn-ghost" href="guests.html">All guest spotlights</a></div>
  <div class="guests">{''.join(guest_card(s) for s in [x['slug'] for x in eps[:HOME_SLOTS]])}</div>
</div></section>
{quotes()}
{wishes()}
{tea()}
{cause()}
{('<section class="adsec"><div class="wrap">' + ad_banner("Home page banner", 2) + '</div></section>') if SHOW_ADS else ""}
{doors()}
"""
    return head("Tucson Small Business Podcast | THE Unhinged AZ Podcast",
                "Real people, real stories, no rehearsed answers. Chris Decker sits down with Tucson and Arizona small business owners and nonprofits. Watch every episode.",
                "index.html", ld(website(), org(), series(eps))) + body + foot()


def guest_card(slug):
    g = GUESTS[slug]
    ep = next(x for x in EPISODES if x["slug"] == slug)
    first = g["links"][0]
    offer = f'<p class="offer">{g["offer"]}</p>' if g.get("offer") else ""
    return f"""<article class="g"><svg class="tube" aria-hidden="true"><rect x="2" y="2" rx="14" ry="14"/></svg>
  <img src="assets/ep-{ep['id']}.jpg" alt="Episode {ep['num']} of THE Unhinged AZ Podcast with {e(ep['guest'])}" loading="lazy" width="1280" height="720">
  <div class="in"><h3 class="biz">{e(g['biz'])}</h3><p class="who">{e(g['who'])}</p><p>{e(g['short'])}</p>{offer}
  <div class="go"><a class="chip solid" href="{first[1]}" target="_blank" rel="noopener">{e(first[0])}</a><a class="chip" href="guests.html#{slug}">Their story</a><button class="chip" style="background:none;cursor:pointer" data-play="{ep['id']}" data-title="{e('Episode ' + str(ep['num']) + ': ' + ep['title'])}">Watch Episode {ep['num']}</button></div></div>
</article>"""


def build_episodes(eps, clips):
    older = eps[HOME_SLOTS:]
    if older:
        grid = f'<div class="ep-list">{"".join(ep_card(x) for x in older)}</div>'
    else:
        grid = '<p class="lead">Every episode is on the home page right now. Older episodes move here as new ones post.</p>'
    clip_cards = "".join(f"""<article class="ep reveal"><button class="thumb" data-play="{c['id']}" data-title="{e(c['title'])}" aria-label="Play {e(c['title'])}"><img src="assets/ep-{c['id']}.jpg" alt="{e(c['title'])}" loading="lazy" width="1280" height="720"><span class="play"><b></b></span><span class="num">{c['seconds']} sec</span></button><div class="body"><div class="meta">Clip &middot; {nice_date(c['date'])}</div><h3 style="font-size:24px">{e(c['title'])}</h3></div></article>""" for c in clips)
    body = f"""
<section class="phero"><div class="wrap">
  <p class="kicker">The archive</p>
  <h1>Every episode<em>from the table.</em></h1>
  <p class="lead">The newest {HOME_SLOTS} episodes live on the <a href="index.html#latest">home page</a>. When a new one posts, the oldest moves here, so nothing is ever listed twice.</p>
  {ad_banner("Episodes page banner", 3) if SHOW_ADS else ""}
</div></section>
<section style="padding-top:20px;padding-bottom:40px"><div class="wrap">
  <div class="section-head"><h2 class="h2" style="margin:0;font-size:clamp(32px,4vw,48px)">Earlier episodes</h2><a class="btn btn-ghost" href="{CHANNEL}" target="_blank" rel="noopener">Subscribe on YouTube</a></div>
  {grid}
</div></section>
<section><div class="wrap">
  <h2 class="h2" style="font-size:clamp(32px,4vw,48px)">Short clips</h2>
  <div class="ep-list">{clip_cards}</div>
</div></section>
{guide(eps)}
{doors()}
"""
    return head("Tucson Podcast Episodes | THE Unhinged AZ Podcast",
                "Watch every episode of THE Unhinged AZ Podcast from Tucson, Arizona: Chris Decker with local business owners and nonprofits, plus short clips from the show.",
                "episodes.html", ld(crumbs(("Episodes", "episodes.html")), series(eps))) + body + foot()


def guide(eps):
    """A plain list of every episode page with its real title, so no episode page is an orphan."""
    rows = "".join(f'<li><a href="{ep_page(x)}">Episode {x["num"]}: {e(x["business"])}</a>'
                   f'<span>{e(x["guest"])} &middot; {nice_date(x["date"])}</span></li>' for x in eps)
    return f"""<section style="padding-top:0"><div class="wrap">
  <h2 class="h2" style="font-size:clamp(32px,4vw,48px)">Episode guide</h2>
  <ul class="guide">{rows}</ul>
</div></section>"""


def spot_html(ep, tag="article", anchor=True):
    g = GUESTS[ep["slug"]]
    links = "".join(f'<a class="chip{" solid" if i == 0 else ""}" href="{u}"{"" if u.startswith("tel:") else " target=\"_blank\" rel=\"noopener\""}>{e(t)}</a>' for i, (t, u) in enumerate(g["links"]))
    books = ""
    if g.get("books"):
        books = '<p style="margin-top:18px"><b>Her books:</b> ' + ", ".join(f'<a href="{u}" target="_blank" rel="noopener">{e(t)}</a>' for t, u in g["books"]) + ".</p>"
    offer = f'<p class="offer">{g["offer"]}</p>' if g.get("offer") else ""
    ident = f' id="{ep["slug"]}"' if anchor else ""
    return f"""<{tag} class="spot"{ident}>
  <div class="media">{ep_card(ep, guest_link=False)}</div>
  <div>
    <p class="kicker">Episode {ep['num']} &middot; {nice_date(ep['date'])}</p>
    <h2>{e(g['biz'])}</h2><p class="who" style="font:600 15px/1.3 var(--body);letter-spacing:.08em;text-transform:uppercase;color:var(--amber)">{e(g['who'])}</p>
    {''.join(f'<p>{e(p)}</p>' for p in g['story'])}
    {f"<blockquote>&ldquo;{e(g['quote'])}&rdquo;</blockquote>" if g['quote'] else ''}
    <p style="margin-bottom:8px"><b>How to support them</b></p>
    <ul>{''.join(f'<li>{e(h)}</li>' for h in g['helps'])}</ul>
    {offer}{books}
    <div class="g links" style="background:none;border:0;overflow:visible"><div class="go">{links}</div></div>
  </div>
</{tag}>"""


def build_episode(ep, eps):
    """One page per episode: the player card, the guest's story and links, and the episodes beside it."""
    i = eps.index(ep)
    near = [x for x in (eps[i - 1] if i > 0 else None, eps[i + 1] if i + 1 < len(eps) else None) if x]
    nav = "".join(f'<li><a href="{ep_page(x)}">{"Newer" if x["num"] > ep["num"] else "Earlier"}: Episode {x["num"]}, {e(x["business"])}</a>'
                  f'<span>{e(x["guest"])} &middot; {nice_date(x["date"])}</span></li>' for x in near)
    body = f"""
<section class="phero"><div class="wrap">
  <p class="kicker">Episode {ep['num']} &middot; {nice_date(ep['date'])} &middot; {ep['minutes']} min</p>
  <h1>{e(ep['business'])}</h1>
  <p class="lead">{e(ep['line'])}</p>
</div></section>
<div class="wrap">{spot_html(ep, tag="section", anchor=False)}</div>
<section style="padding-top:0"><div class="wrap">
  <h2 class="h2" style="font-size:clamp(32px,4vw,48px)">More from the table</h2>
  <ul class="guide">{nav}<li><a href="episodes.html">Every episode</a><span>The full archive and short clips</span></li></ul>
</div></section>
{doors()}
"""
    title = f"Ep {ep['num']}: {ep['business']} | {BRAND}"
    if len(title) > 62:
        title = f"Ep {ep['num']}: {ep['business']} | Unhinged AZ Podcast"
    desc = (f"{ep['guest']} of {ep['business']} on Episode {ep['num']} of THE Unhinged AZ Podcast in Tucson, Arizona. "
            f"Watch it and support the guest.")
    return head(title, desc, ep_page(ep), ld(crumbs(("Episodes", "episodes.html"), (f"Episode {ep['num']}", ep_page(ep))), episode_ld(ep)),
                day=True, image=f"assets/ep-{ep['id']}.jpg", og_type="video.episode") + body + foot()


def sitemap(pages, eps):
    today = datetime.date.today().isoformat()
    newest = eps[0]["date"]
    dated = {ep_page(x): x["date"] for x in eps}
    for p in ("index.html", "episodes.html", "guests.html"):
        dated[p] = newest
    rows = "".join(f"  <url><loc>{page_url(p)}</loc><lastmod>{dated.get(p, today)}</lastmod></url>\n" for p in pages)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n'


def robots():
    if not INDEXABLE:
        return "User-agent: *\nDisallow: /\n"
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n"


def build_guests(eps):
    spots = [spot_html(ep) for ep in eps]
    body = f"""
<section class="phero"><div class="wrap">
  <p class="kicker">Guest spotlights</p>
  <h1>Go support<em>the guests.</em></h1>
  <p class="lead">Every guest on the show is a business, a cause, or a person worth showing up for. Here is who they are, what they do, and where to find them. Tell them you heard them on THE Unhinged AZ Podcast.</p>
  {ad_banner("Guests page banner", 4) if SHOW_ADS else ""}
</div></section>
<div class="wrap">{''.join(spots)}</div>
{doors()}
"""
    return head("Tucson Guest Spotlights | THE Unhinged AZ Podcast",
                f"Meet and support the Tucson businesses and nonprofits featured on THE Unhinged AZ Podcast, from {eps[0]['business']} to {eps[-1]['business']}.",
                "guests.html", ld(crumbs(("Guests", "guests.html"))), day=True) + body + foot()


def build_about():
    body = """
<section class="phero"><div class="wrap">
  <p class="kicker">About the show</p>
  <h1 class="inl">Shining a light <em>on Arizona.</em></h1>
  <p class="lead">THE Unhinged AZ Podcast was created to showcase the stories of the small businesses, nonprofits and people in Arizona's communities, and to be a pillar of support for them. The guests are business owners, entrepreneurs, creators, community leaders and local personalities. The questions are about what they built, what went wrong, what went right, and everything in between.</p>
""" + (ad_banner("About page banner", 5) if SHOW_ADS else "") + """
</div></section>
<section style="padding-top:10px"><div class="wrap host">
  <img src="assets/ep-OVoxAJy_Rug.jpg" alt="Chris Decker in the THE Unhinged AZ Podcast studio" width="1280" height="720">
  <div>
    <p class="kicker">Your host</p>
    <h2 class="h2">Chris<em>Decker</em></h2>
    <p>Chris is a Tucson guy, a former Division 1 athlete at the University of Arizona, and a mortgage loan officer who has built his business on relationships rather than bought leads. He has been going to some of these places for twenty years, and he started the show to get more eyes on the people who make them run.</p>
    <p>He hosts a monthly happy hour that started with three people and now draws more than thirty. On the show he has picked up a bar tab for the neighborhood and pledged to match donations for a guest's nonprofit. He is working on bringing financial literacy courses into middle and high schools, because credit, a 401(k) and gross versus net pay are rarely taught.</p>
    <p class="script" style="font-size:26px;margin-top:20px">&ldquo;You are who you surround yourself with. I want to surround myself with good people.&rdquo;</p>
  </div>
</div></section>
<section style="padding-top:0"><div class="wrap">
  <div class="facts">
    <div class="reveal"><b>Local first</b>Every guest so far is from Tucson. The show is here to send business, donors and customers their way.</div>
    <div class="reveal"><b>No script</b>No polished corporate answers and no boring business talk. The hard parts are part of the story.</div>
    <div class="reveal"><b>Give back</b>Community is everything. The show promotes the guests' businesses, causes and events, and asks the audience to show up.</div>
  </div>
  <p style="margin-top:34px">Selena Santana joined Chris at the table for the first two episodes.</p>
</div></section>
""" + doors()
    return head("About Host Chris Decker | THE Unhinged AZ Podcast",
                "Why THE Unhinged AZ Podcast exists and who hosts it: Chris Decker of Tucson, Arizona, putting local small businesses and nonprofits first. Meet the host.",
                "about.html", ld(crumbs(("About", "about.html")), dict(HOST, homeLocation={"@type": "Place", "name": "Tucson, Arizona"})), day=True) + body + foot()


def build_cookies():
    body = """
<section class="phero"><div class="wrap">
  <p class="kicker">Cookie Policy</p>
  <h1>Your browser,<em>your choice.</em></h1>
  <p class="lead">This site stores very little, and nothing for advertising.</p>
</div></section>
<section style="padding-top:10px"><div class="wrap policy">
  <h2>What this site stores</h2>
  <p>This site sets no cookies for advertising. It keeps three small things in your own browser, and only when you use them: your cookie choice, so the notice does not ask again; any accessibility settings you turn on, such as larger text or higher contrast; and a note that the call assistant already greeted you, which clears when you close the tab.</p>
  <p>All of it stays on your device, and accepting or declining leaves the site working the same way.</p>
  <h2>Google Analytics, only if you choose Accept</h2>
  <p>If you choose Accept, the site loads Google Analytics, which sets two cookies, _ga and _ga_VT65F69L0S, to count visits and see which pages people read. Google receives those counts. If you choose Decline, or make no choice, Google Analytics never loads and neither cookie is set.</p>
</div></section>
<section style="padding-top:0"><div class="wrap policy">
  <h2>Videos on this site</h2>
  <p>Episodes play from YouTube. When you press play, YouTube may set its own cookies under its own policy.</p>
  <h2>How to change or clear it</h2>
  <p>Use the cookie button in the corner of any page to change your choice, or clear this site's data in your browser settings to remove everything listed here.</p>
  <p><a class="btn btn-red" href="index.html">Back to the show</a></p>
</div></section>
"""
    return head("Cookie Policy | THE Unhinged AZ Podcast",
                "What THE Unhinged AZ Podcast website stores in your browser, when Google Analytics loads, and how to change or clear your choice at any time.",
                "cookies.html", ld(crumbs(("Cookie Policy", "cookies.html"))), day=True) + body + foot()


def build_form():
    body = f"""
<section class="phero" style="padding-bottom:10px"><div class="wrap">
  <p class="kicker">Get Unhinged</p>
  <h1>Pull up<em>a chair.</em></h1>
</div></section>
<section style="padding-top:20px"><div class="wrap formwrap">
  <div>
    <p class="lead">Chris is looking for Arizona business owners, entrepreneurs, nonprofits, creators and people with a story worth hearing. Pick what you are here for and tell us about it.</p>
    <div class="facts" style="grid-template-columns:1fr;margin-top:26px">
      <div><b>Be a guest</b>Tell the story behind what you built. Guests get an episode, a spotlight on this site with links to their business, and a push from the show.</div>
      <div><b>Nominate someone</b>Know a business owner or a cause Arizona should hear about? Send their name and why.</div>
      <div><b>Advertise</b>Showcase your business during the podcast. Chris will send the current advertising&nbsp;packages.</div>
    </div>
    <p style="margin-top:22px">Prefer email? Chris will get back to you if you write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  </div>
  <div>
  <form class="form getu" novalidate>
    <fieldset class="pick"><legend>I want to</legend>
      <label><input type="radio" name="kind" value="guest" checked id="guest">Be a guest</label>
      <label><input type="radio" name="kind" value="nominate" id="nominate">Nominate someone</label>
      <label><input type="radio" name="kind" value="advertise" id="advertise">Advertise</label>
    </fieldset>
    <p class="err" role="alert"></p>
    <div class="two">
      <div class="field"><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" required data-label="your name"></div>
      <div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required data-label="a valid email"></div>
    </div>
    <div class="two">
      <div class="field"><label for="f-phone">Mobile phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div>
      <div class="field"><label for="f-city">Where in Arizona</label><select id="f-city" name="city"><option>Tucson</option><option>Phoenix and the Valley</option><option>Somewhere else in Arizona</option><option>Outside Arizona</option></select></div>
    </div>
    <div data-only="guest advertise">
      <div class="two">
        <div class="field"><label for="f-biz">Business or organization</label><input id="f-biz" name="business" autocomplete="organization" required data-label="your business or organization"></div>
        <div class="field"><label for="f-web">Website or social</label><input id="f-web" name="website" placeholder="Optional"></div>
      </div>
    </div>
    <div data-only="nominate">
      <div class="two">
        <div class="field"><label for="f-nom">Who should Chris talk to?</label><input id="f-nom" name="nominee" required data-label="who you are nominating"></div>
        <div class="field"><label for="f-nombiz">Their business or cause</label><input id="f-nombiz" name="nominee_business" placeholder="Optional"></div>
      </div>
    </div>
    <div data-only="guest"><div class="field"><label for="f-story">What's the story?</label><textarea id="f-story" name="story" required data-label="a few lines about your story" placeholder="How you started, what almost broke you, what you are proud of."></textarea></div></div>
    <div data-only="nominate"><div class="field"><label for="f-why">Why should Arizona hear from them?</label><textarea id="f-why" name="why" required data-label="why Arizona should hear from them"></textarea></div></div>
    <div data-only="advertise">
      <p style="margin:0 0 8px;font-weight:600">What are you interested in?</p>
      <div class="checks">
        <label><input type="checkbox" name="interest" value="episode">A mention during an episode</label>
        <label><input type="checkbox" name="interest" value="segment">Sponsoring a segment or an episode</label>
        <label><input type="checkbox" name="interest" value="site">A spotlight on this website</label>
        <label><input type="checkbox" name="interest" value="event">An event or promotion of your own</label>
      </div>
      <div class="field"><label for="f-promo">What would you like to promote?</label><textarea id="f-promo" name="promote" required data-label="what you would like to promote"></textarea></div>
    </div>
    <button class="btn btn-red" type="submit" style="width:100%">Pitch my story</button>
    <p class="demo-note">Demo form. In the live site this goes straight to Chris and the show's inbox.</p>
  </form>
  <div class="done form" tabindex="-1" role="status"><h3>Got it.</h3><p data-msg></p><p class="demo-note">Demo. Nothing was sent.</p><a class="btn btn-ghost" href="episodes.html" style="margin-top:14px">Watch an episode</a></div>
  </div>
</div></section>
"""
    return head("Be a Guest on a Tucson Podcast | THE Unhinged AZ Podcast",
                "Pitch your story, nominate an Arizona business or cause, or ask for the advertising packages on THE Unhinged AZ Podcast, recorded in Tucson, Arizona.",
                "get-unhinged.html", ld(crumbs(("Get Unhinged", "get-unhinged.html"))), day=True) + body + foot()


def sync():
    """Ask the channel for its uploads and add any full episode the manifest lacks."""
    out = subprocess.run([sys.executable, "-m", "yt_dlp", "--no-update", "--flat-playlist", "--print", "%(id)s\t%(title)s", CHANNEL + "/videos"],
                         capture_output=True, text=True).stdout
    data = json.loads(DATA.read_text(encoding="utf-8"))
    known = {x["id"] for x in data["episodes"]} | {x["id"] for x in data["clips"]}
    new = [l.split("\t", 1) for l in out.splitlines() if "\t" in l and l.split("\t")[0] not in known]
    for vid, title in new:
        print(f"NEW upload not in the manifest: {vid} {title}. Add it to src/episodes.json with its guest and slug, then build.")
    return new


def keep_last_words(html_text):
    """Tie the last two words of every paragraph, list item and quote with a no-break space, so a line never ends on one word alone."""
    def tie(m):
        inner = m.group(3)
        pos, in_tag = [], False
        for i, ch in enumerate(inner):
            if ch == "<": in_tag = True
            elif ch == ">": in_tag = False
            elif ch == " " and not in_tag: pos.append(i)
        if not pos: return m.group(0)
        i = pos[-1]
        inner = inner[:i] + "&nbsp;" + inner[i + 1:]
        inner = re.sub(r"(\S+) (\S*@\S+)", r"\1&nbsp;\2", inner)
        return "<%s%s>%s</%s>" % (m.group(1), m.group(2), inner, m.group(1))
    return re.sub(r"<(p|li|blockquote)((?:\s[^>]*)?)>(.*?)</\1>", tie, html_text, flags=re.S)


if __name__ == "__main__":
    if "--sync" in sys.argv:
        sync()
    data = json.loads(DATA.read_text(encoding="utf-8"))
    EPISODES = sorted(data["episodes"], key=lambda x: x["date"], reverse=True)
    pages = {
        "index.html": build_home(EPISODES),
        "episodes.html": build_episodes(EPISODES, data["clips"]),
        "guests.html": build_guests(EPISODES),
        "about.html": build_about(),
        "get-unhinged.html": build_form(),
        "cookies.html": build_cookies(),
    }
    for ep in EPISODES:
        pages[ep_page(ep)] = build_episode(ep, EPISODES)
    for name, text in pages.items():
        (ROOT / name).write_text(keep_last_words(text) if name.endswith(".html") else text, encoding="utf-8")
        print("wrote", name)
    (ROOT / "sitemap.xml").write_text(sitemap(list(pages), EPISODES), encoding="utf-8")
    (ROOT / "robots.txt").write_text(robots(), encoding="utf-8")
    print(f"wrote sitemap.xml ({len(pages)} URLs) and robots.txt (indexable: {INDEXABLE}, site: {SITE})")
    on_home = [x["num"] for x in EPISODES[:HOME_SLOTS]]
    archived = [x["num"] for x in EPISODES[HOME_SLOTS:]]
    print(f"home: episodes {on_home}; archive: episodes {archived}")
