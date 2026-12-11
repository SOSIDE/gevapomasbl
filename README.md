# GEVAPOM ASBL — identité visuelle, site web et document de projet

**GEVAPOM** — Groupe Engagé pour les Valeurs Positives des Ménages, Bukavu (Sud-Kivu, RD Congo).

| Dossier | Contenu | Régénérer |
| --- | --- | --- |
| `branding/` | Emblème et logos (SVG, PNG, ICO), générés depuis une seule géométrie | `python branding/generate.py` (Pillow) |
| `site/` | Site web statique (5 pages), déployé sur Vercel | `python site/src/build_site.py` |
| `projet/` | Document de projet GEVAPOM EDU-CONTROL (Word + PDF) | `cd projet/source && npm install && node build.js` puis `finalize.ps1` (Word) |

Ordre conseillé après une modification du logo : `generate.py`, puis `build_site.py`, puis `build.js`.

## Déploiement

Le site est servi par Vercel depuis le dossier `site/` (voir `vercel.json`) : https://gevapomasbl.vercel.app

Aperçu local : `python -m http.server 8765 --directory site`
