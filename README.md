# 🔍 OSINTool

> **Un seul nom. Toute la surface d'exposition.**

OSINTool est un outil OSINT *(Open Source Intelligence)* en ligne de commande qui recherche la présence numérique d'un pseudonyme sur **24 plateformes** simultanément — GitHub, Reddit, TikTok, LinkedIn, et bien d'autres — en quelques secondes.

Conçu pour les analystes en cybersécurité, il s'appuie sur une architecture multithreadée inspirée de [Sherlock Project](https://github.com/sherlock-project/sherlock), avec détection WAF, exports multiformats et une interface claire et colorée.

---

## 📋 Table des matières

- [Aperçu](#-aperçu)
- [Fonctionnalités](#-fonctionnalités)
- [Plateformes supportées](#-plateformes-supportées)
- [Installation](#-installation)
- [Usage](#-usage)
- [Options](#-options)
- [Exemples](#-exemples)
- [Exports](#-exports)
- [Architecture](#-architecture)
- [Limitations](#-limitations)
- [Avertissement légal](#-avertissement-légal)

---

## 🖥️ Aperçu

```
[*] Recherche de 'johndoe' sur 24 plateformes...

[+] GitHub    : https://github.com/johndoe
[+] Reddit    : https://www.reddit.com/user/johndoe
[+] Medium    : https://medium.com/@johndoe
[+] Dev.to    : https://dev.to/johndoe
[-] TikTok    : Non trouvé
[!] Instagram : Bloqué (WAF)

============================================================
Résumé pour 'johndoe':
  [+] Profils trouvés  : 4
  [!] Sites bloqués    : 1
  [?] Erreurs          : 0
============================================================

Profils détectés :
  → GitHub    : https://github.com/johndoe
  → Reddit    : https://www.reddit.com/user/johndoe
  → Medium    : https://medium.com/@johndoe
  → Dev.to    : https://dev.to/johndoe
```

---

## ✨ Fonctionnalités

- 🚀 **Recherche parallèle** sur 24 plateformes via multithreading
- 🎯 **Double méthode de détection** : code HTTP ou présence de message dans la page
- 🛡️ **Détection WAF** : identifie les sites bloquant les bots (Cloudflare, AWS WAF, PerimeterX...)
- 📊 **Exports multiformats** : TXT, CSV, JSON horodatés
- 🎛️ **Filtrage par site** : ciblez uniquement les plateformes qui vous intéressent
- 🎨 **Interface colorée** avec résumé final clair
- ⚡ **Configurable** : timeout, threads, verbosité

---

## 🌐 Plateformes supportées

| Plateforme   | Méthode de détection | Plateforme   | Méthode de détection |
|--------------|----------------------|--------------|----------------------|
| GitHub       | Code HTTP            | TikTok       | Code HTTP            |
| GitLab       | Code HTTP            | Twitch       | Code HTTP            |
| Twitter / X  | Code HTTP            | YouTube      | Code HTTP            |
| Instagram    | Message HTML         | SoundCloud   | Code HTTP            |
| Reddit       | Code HTTP            | Flickr       | Code HTTP            |
| LinkedIn     | Code HTTP            | VK           | Code HTTP            |
| Pinterest    | Code HTTP            | Keybase      | Code HTTP            |
| Medium       | Code HTTP            | Gravatar     | Code HTTP            |
| Dev.to       | Code HTTP            | About.me     | Code HTTP            |
| HackerNews   | Message HTML         | Pastebin     | Code HTTP            |
| Docker Hub   | Code HTTP            | Mastodon     | Code HTTP            |
| npm          | Code HTTP            | PyPI         | Code HTTP            |

> Pour voir la liste complète à jour : `python osintool.py --list-sites`

---

## ⚙️ Installation

### Prérequis

- Python **3.9+**
- pip

### Étapes

```bash
# 1. Cloner le dépôt
git clone https://github.com/votre-org/osintool.git
cd osintool

# 2. (Optionnel) Créer un environnement virtuel
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows

# 3. Installer les dépendances
pip install requests colorama
```

---

## 🚀 Usage

```bash
python osintool.py <username> [options]
```

### Syntaxe de base

```bash
python osintool.py johndoe
```

---

## 🎛️ Options

| Option            | Raccourci | Description                                          | Défaut      |
|-------------------|-----------|------------------------------------------------------|-------------|
| `username`        | —         | Pseudonyme à rechercher *(obligatoire)*              | —           |
| `--verbose`       | `-v`      | Affiche aussi les non-trouvés, erreurs et sites bloqués | `off`    |
| `--timeout N`     | `-t N`    | Secondes d'attente max par site                      | `10`        |
| `--threads N`     | `-T N`    | Nombre de requêtes parallèles (max 20)               | `10`        |
| `--site NOM`      | `-s NOM`  | Limiter la recherche à un site (répétable)           | tous        |
| `--txt`           | —         | Exporter un rapport `.txt`                           | `off`       |
| `--csv`           | —         | Exporter un rapport `.csv`                           | `off`       |
| `--json`          | —         | Exporter un rapport `.json`                          | `off`       |
| `--list-sites`    | —         | Lister toutes les plateformes supportées             | —           |

---

## 💡 Exemples

```bash
# Recherche simple
python osintool.py johndoe

# Mode verbose : affiche tout, y compris les non-trouvés
python osintool.py johndoe -v

# Exporter tous les formats
python osintool.py johndoe --txt --csv --json

# Limiter à GitHub et GitLab uniquement
python osintool.py johndoe --site GitHub --site GitLab

# Ajuster le timeout et les threads pour les connexions lentes
python osintool.py johndoe --timeout 20 --threads 5

# Recherche rapide sur les plateformes dev
python osintool.py johndoe -s GitHub -s GitLab -s npm -s PyPI -s "Docker Hub"

# Lister toutes les plateformes supportées
python osintool.py --list-sites
```

---

## 📁 Exports

Les fichiers sont horodatés automatiquement au format `<username>_YYYYMMDD_HHMMSS.<ext>`.

### Rapport TXT (`--txt`)

```
Rapport OSINTool — Utilisateur : johndoe
Date : 2026-03-14 10:42:00
============================================================

Profils trouvés : 4

[+] GitHub: https://github.com/johndoe
[+] Reddit: https://www.reddit.com/user/johndoe
[+] Medium: https://medium.com/@johndoe
[+] Dev.to: https://dev.to/johndoe
```

### Rapport CSV (`--csv`)

```csv
site,url,statut,temps_ms,detail
GitHub,https://github.com/johndoe,Trouvé,312,
Reddit,https://www.reddit.com/user/johndoe,Trouvé,487,
TikTok,https://www.tiktok.com/@johndoe,Non trouvé,203,
Instagram,https://www.instagram.com/johndoe/,Bloqué (WAF),891,Bloqué par WAF/bot-detection
```

### Rapport JSON (`--json`)

```json
{
  "username": "johndoe",
  "date": "2026-03-14T10:42:00",
  "results": [
    {
      "site": "GitHub",
      "url": "https://github.com/johndoe",
      "status": "Trouvé",
      "time_ms": 312,
      "detail": ""
    }
  ]
}
```

---

## 🏗️ Architecture

```
osintool.py
│
├── SITES {}              ← Dictionnaire des 24 plateformes (URL + méthode)
│
├── check_site()          ← Requête HTTP + détection WAF + analyse réponse
├── run_search()          ← Orchestration multithreadée (ThreadPoolExecutor)
├── print_result()        ← Affichage coloré (colorama)
├── print_summary()       ← Résumé final
│
├── export_txt()          ← Export rapport texte
├── export_csv()          ← Export tableur
├── export_json()         ← Export données structurées
│
└── main()                ← Point d'entrée + parsing argparse
```

### Méthodes de détection

| Méthode        | Fonctionnement                                                  |
|----------------|-----------------------------------------------------------------|
| `status_code`  | Profil trouvé si HTTP 2xx, absent si code dans la liste `not_found` (ex. 404) |
| `message`      | Profil trouvé si les chaînes d'erreur connues sont **absentes** du HTML |

### Détection WAF

L'outil identifie automatiquement les réponses bloquées par :
- **Cloudflare** (challenge page)
- **AWS WAF** (AwsWafIntegration)
- **PerimeterX / Human Security**

Ces résultats sont marqués `Bloqué (WAF)` et non comptabilisés comme faux négatifs.

---

## ⚠️ Limitations

- Certaines plateformes (Instagram, LinkedIn) bloquent fréquemment les requêtes automatisées
- Les résultats peuvent varier selon votre adresse IP et votre région
- Un pseudonyme trouvé sur une plateforme ne signifie pas qu'il appartient à la même personne
- L'outil ne contourne pas les authentifications ni les contenus privés

---

## ⚖️ Avertissement légal

Cet outil est conçu pour des usages **légitimes et autorisés** uniquement :

- Audit de sa propre empreinte numérique
- Investigations OSINT dans le cadre d'une mission légale
- Recherche en cybersécurité sur des environnements autorisés

> L'utilisation de cet outil sans autorisation explicite sur des cibles tierces peut être **illégale** selon la législation en vigueur dans votre pays (notamment la loi sur la cybercriminalité au Bénin — Loi n°2017-20).
>
> Les auteurs déclinent toute responsabilité en cas d'usage abusif.

---

## 📄 Licence

MIT License — voir le fichier `LICENSE` pour plus de détails.

---

*Inspiré de [Sherlock Project](https://github.com/sherlock-project/sherlock) — MIT License*
