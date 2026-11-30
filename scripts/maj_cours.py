"""
Récupère les cours de clôture des actions sur brvm.org et met à jour :
  - data/cours.json      (lu par index.html à chaque ouverture)
  - data/historique.csv  (un historique qui s'allonge à chaque exécution)
Lancé automatiquement chaque lundi matin par GitHub Actions.
Test local : python scripts/maj_cours.py [fichier_html_local]
"""
import csv, json, re, sys, unicodedata
from datetime import datetime, timezone
from pathlib import Path
from html.parser import HTMLParser

URL = "https://www.brvm.org/fr/cours-actions/0"
RACINE = Path(__file__).resolve().parent.parent
F_JSON = RACINE / "data" / "cours.json"
F_HIST = RACINE / "data" / "historique.csv"
MOIS = {"janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7,
        "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11, "decembre": 12}


class Tables(HTMLParser):
    """Extrait toutes les tables HTML sous forme de listes de lignes."""
    def __init__(self):
        super().__init__(); self.tables = []; self.row = None; self.cell = None; self.depth = 0
    def handle_starttag(self, tag, a):
        if tag == "table": self.depth += 1; self.tables.append([])
        elif tag == "tr" and self.depth: self.row = []
        elif tag in ("td", "th") and self.row is not None: self.cell = []
    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split())); self.cell = None
        elif tag == "tr" and self.row is not None:
            if self.row: self.tables[-1].append(self.row)
            self.row = None
        elif tag == "table" and self.depth: self.depth -= 1
    def handle_data(self, d):
        if self.cell is not None: self.cell.append(d)


def sans_accent(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def nombre(s):
    s = s.replace("\xa0", "").replace(" ", "").replace(" ", "").replace(",", ".")
    try:
        x = float(s)
        return int(x) if x.is_integer() else x
    except ValueError: return None


def date_seance(html):
    txt = sans_accent(re.sub(r"<[^>]+>", " ", html))
    m = re.search(r"derniere mise a jour\s*:?\s*\w+,?\s*(\d{1,2})\s+([a-z]+),?\s+(\d{4})", txt)
    if m and m.group(2) in MOIS:
        return f"{int(m.group(1)):02d}/{MOIS[m.group(2)]:02d}/{m.group(3)}"
    return None


def extraire(html):
    p = Tables(); p.feed(html)
    for t in p.tables:
        if not t: continue
        entete = [sans_accent(h) for h in t[0]]
        if not (any("symbole" in h for h in entete) and any("cloture" in h for h in entete)):
            continue
        i_sym = next(i for i, h in enumerate(entete) if "symbole" in h)
        i_nom = next((i for i, h in enumerate(entete) if h.startswith("nom")), None)
        i_vol = next(i for i, h in enumerate(entete) if "volume" in h)
        i_clo = next(i for i, h in enumerate(entete) if "cloture" in h)
        i_vei = next((i for i, h in enumerate(entete) if "veille" in h), None)
        i_var = next((i for i, h in enumerate(entete) if "variation" in h), None)
        cours = {}
        for r in t[1:]:
            if len(r) <= max(i_sym, i_vol, i_clo): continue
            sym = r[i_sym].strip().upper()
            c, v = nombre(r[i_clo]), nombre(r[i_vol])
            if not re.fullmatch(r"[A-Z]{3,6}", sym) or not c: continue
            cours[sym] = {"c": c, "v": v or 0,
                          "veille": nombre(r[i_vei]) if i_vei is not None else None,
                          "var": nombre(r[i_var]) if i_var is not None else None,
                          "nom": r[i_nom] if i_nom is not None else ""}
        if len(cours) >= 20:
            return cours
    raise SystemExit("ERREUR : tableau des cours introuvable sur la page (la structure du site a peut-être changé).")


def main():
    if len(sys.argv) > 1:
        html = Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        import urllib.request
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (screener-brvm)"})
        html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    cours = extraire(html)
    date = date_seance(html) or datetime.now(timezone.utc).strftime("%d/%m/%Y")
    F_JSON.parent.mkdir(exist_ok=True)
    F_JSON.write_text(json.dumps({"date": date, "source": "brvm.org",
                                  "maj": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                  "cours": cours}, ensure_ascii=False, indent=1), encoding="utf-8")
    deja = set()
    if F_HIST.exists():
        with F_HIST.open(encoding="utf-8") as f:
            deja = {(r["date"], r["symbole"]) for r in csv.DictReader(f, delimiter=";")}
    nouveau = not F_HIST.exists()
    with F_HIST.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        if nouveau: w.writerow(["date", "symbole", "cours", "volume"])
        for s, d in sorted(cours.items()):
            if (date, s) not in deja: w.writerow([date, s, d["c"], d["v"]])
    print(f"OK : {len(cours)} actions, séance du {date}")


if __name__ == "__main__":
    main()
