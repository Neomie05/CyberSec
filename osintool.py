#!/usr/bin/env python3
"""
OSINTool - Recherche de pseudonymes sur les réseaux sociaux
Basé sur l'architecture de Sherlock Project (open source MIT)
Usage: python osintool.py <username> [options]
"""

import requests
import argparse
import csv
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from colorama import Fore, Style, init
from enum import Enum
from time import monotonic

init(autoreset=True)

# ──────────────────────────────────────────────
# Statuts possibles pour chaque résultat
# ──────────────────────────────────────────────
class Status(Enum):
    FOUND     = "Trouvé"
    NOT_FOUND = "Non trouvé"
    ERROR     = "Erreur"
    BLOCKED   = "Bloqué (WAF)"

# ──────────────────────────────────────────────
# Sites à vérifier
# ──────────────────────────────────────────────
SITES = {
    "GitHub":       {"url": "https://github.com/{}",                  "method": "status_code", "not_found": [404]},
    "GitLab":       {"url": "https://gitlab.com/{}",                  "method": "status_code", "not_found": [404]},
    "Twitter/X":    {"url": "https://twitter.com/{}",                 "method": "status_code", "not_found": [404]},
    "Instagram":    {"url": "https://www.instagram.com/{}/",          "method": "message",     "not_found": ["Page Not Found", "Sorry, this page"]},
    "TikTok":       {"url": "https://www.tiktok.com/@{}",             "method": "status_code", "not_found": [404]},
    "Reddit":       {"url": "https://www.reddit.com/user/{}",         "method": "status_code", "not_found": [404]},
    "Pinterest":    {"url": "https://www.pinterest.com/{}/",          "method": "status_code", "not_found": [404]},
    "LinkedIn":     {"url": "https://www.linkedin.com/in/{}",         "method": "status_code", "not_found": [404, 999]},
    "DevTo":        {"url": "https://dev.to/{}",                      "method": "status_code", "not_found": [404]},
    "HackerNews":   {"url": "https://news.ycombinator.com/user?id={}", "method": "message",    "not_found": ["No such user"]},
    "Keybase":      {"url": "https://keybase.io/{}",                  "method": "status_code", "not_found": [404]},
    "Medium":       {"url": "https://medium.com/@{}",                 "method": "status_code", "not_found": [404]},
    "Mastodon":     {"url": "https://mastodon.social/@{}",            "method": "status_code", "not_found": [404]},
    "Docker Hub":   {"url": "https://hub.docker.com/u/{}",            "method": "status_code", "not_found": [404]},
    "npm":          {"url": "https://www.npmjs.com/~{}",              "method": "status_code", "not_found": [404]},
    "PyPI":         {"url": "https://pypi.org/user/{}/",              "method": "status_code", "not_found": [404]},
    "Gravatar":     {"url": "https://en.gravatar.com/{}",             "method": "status_code", "not_found": [404]},
    "About.me":     {"url": "https://about.me/{}",                    "method": "status_code", "not_found": [404]},
    "Pastebin":     {"url": "https://pastebin.com/u/{}",              "method": "status_code", "not_found": [404]},
    "Twitch":       {"url": "https://www.twitch.tv/{}",               "method": "status_code", "not_found": [404]},
    "YouTube":      {"url": "https://www.youtube.com/@{}",            "method": "status_code", "not_found": [404]},
    "SoundCloud":   {"url": "https://soundcloud.com/{}",              "method": "status_code", "not_found": [404]},
    "Flickr":       {"url": "https://www.flickr.com/people/{}",       "method": "status_code", "not_found": [404]},
    "VK":           {"url": "https://vk.com/{}",                      "method": "status_code", "not_found": [404]},
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:129.0) Gecko/20100101 Firefox/129.0",
}

WAF_SIGNATURES = [
    "challenge-error-text",
    "AwsWafIntegration",
    "loading-spinner{visibility:hidden}",
    "perimeterxIdentifiers",
]

# ──────────────────────────────────────────────
# Vérification d'un site
# ──────────────────────────────────────────────
def check_site(site_name: str, site_info: dict, username: str, timeout: int) -> dict:
    url = site_info["url"].format(username)
    start = monotonic()
    result = {
        "site":     site_name,
        "url":      url,
        "status":   Status.ERROR,
        "time_ms":  None,
        "detail":   "",
    }

    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout, allow_redirects=True)
        elapsed = int((monotonic() - start) * 1000)
        result["time_ms"] = elapsed

        # Détection WAF
        if any(sig in r.text for sig in WAF_SIGNATURES):
            result["status"] = Status.BLOCKED
            result["detail"] = "Bloqué par WAF/bot-detection"
            return result

        method = site_info["method"]

        if method == "status_code":
            if r.status_code in site_info["not_found"]:
                result["status"] = Status.NOT_FOUND
            elif 200 <= r.status_code < 300:
                result["status"] = Status.FOUND
            else:
                result["status"] = Status.NOT_FOUND
                result["detail"] = f"HTTP {r.status_code}"

        elif method == "message":
            found = True
            for msg in site_info["not_found"]:
                if msg in r.text:
                    found = False
                    break
            result["status"] = Status.FOUND if found else Status.NOT_FOUND

    except requests.exceptions.Timeout:
        result["detail"] = "Timeout"
    except requests.exceptions.ConnectionError:
        result["detail"] = "Connexion impossible"
    except requests.exceptions.RequestException as e:
        result["detail"] = str(e)

    return result

# ──────────────────────────────────────────────
# Affichage coloré
# ──────────────────────────────────────────────
def print_result(r: dict, verbose: bool):
    time_str = f" [{r['time_ms']}ms]" if r["time_ms"] and verbose else ""

    if r["status"] == Status.FOUND:
        print(
            Style.BRIGHT + Fore.WHITE + "[" +
            Fore.GREEN + "+" +
            Fore.WHITE + "]" +
            Fore.CYAN + time_str +
            Fore.GREEN + f" {r['site']}: " +
            Style.RESET_ALL + r["url"]
        )
    elif r["status"] == Status.BLOCKED:
        if verbose:
            print(
                Style.BRIGHT + Fore.WHITE + "[" +
                Fore.YELLOW + "!" +
                Fore.WHITE + "]" +
                Fore.YELLOW + f" {r['site']}: {r['detail']}"
            )
    elif r["status"] == Status.ERROR:
        if verbose:
            print(
                Style.BRIGHT + Fore.WHITE + "[" +
                Fore.RED + "?" +
                Fore.WHITE + "]" +
                Fore.RED + f" {r['site']}: {r['detail']}"
            )
    else:
        if verbose:
            print(
                Style.BRIGHT + Fore.WHITE + "[" +
                Fore.RED + "-" +
                Fore.WHITE + "]" +
                Fore.WHITE + f" {r['site']}: Non trouvé"
            )

# ──────────────────────────────────────────────
# Export des résultats
# ──────────────────────────────────────────────
def export_txt(results: list, username: str, filepath: str):
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"Rapport OSINTool — Utilisateur : {username}\n")
        f.write(f"Date : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 60 + "\n\n")
        found = [r for r in results if r["status"] == Status.FOUND]
        f.write(f"Profils trouvés : {len(found)}\n\n")
        for r in found:
            f.write(f"[+] {r['site']}: {r['url']}\n")
    print(Fore.GREEN + f"\n[✓] Rapport TXT exporté : {filepath}")

def export_csv(results: list, username: str, filepath: str):
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["site", "url", "statut", "temps_ms", "detail"])
        for r in results:
            writer.writerow([r["site"], r["url"], r["status"].value, r["time_ms"], r["detail"]])
    print(Fore.GREEN + f"[✓] Rapport CSV exporté : {filepath}")

def export_json(results: list, username: str, filepath: str):
    data = {
        "username": username,
        "date": datetime.now().isoformat(),
        "results": [
            {**r, "status": r["status"].value}
            for r in results
        ]
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(Fore.GREEN + f"[✓] Rapport JSON exporté : {filepath}")

# ──────────────────────────────────────────────
# Recherche principale
# ──────────────────────────────────────────────
def run_search(username: str, sites: dict, timeout: int, threads: int, verbose: bool) -> list:
    print(
        Style.BRIGHT + Fore.GREEN + "\n[" +
        Fore.YELLOW + "*" +
        Fore.GREEN + f"] Recherche de " +
        Fore.WHITE + f"'{username}'" +
        Fore.GREEN + f" sur {len(sites)} plateformes...\n"
    )

    results = []
    with ThreadPoolExecutor(max_workers=threads) as executor:
        futures = {
            executor.submit(check_site, name, info, username, timeout): name
            for name, info in sites.items()
        }
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            print_result(result, verbose)

    return results

# ──────────────────────────────────────────────
# Résumé final
# ──────────────────────────────────────────────
def print_summary(results: list, username: str):
    found   = [r for r in results if r["status"] == Status.FOUND]
    blocked = [r for r in results if r["status"] == Status.BLOCKED]
    errors  = [r for r in results if r["status"] == Status.ERROR]

    print("\n" + "=" * 60)
    print(Style.BRIGHT + Fore.GREEN + f"Résumé pour '{username}':")
    print(Fore.GREEN  + f"  [+] Profils trouvés  : {len(found)}")
    print(Fore.YELLOW + f"  [!] Sites bloqués    : {len(blocked)}")
    print(Fore.RED    + f"  [?] Erreurs          : {len(errors)}")
    print("=" * 60)

    if found:
        print(Style.BRIGHT + Fore.GREEN + "\nProfils détectés :")
        for r in found:
            print(f"  → {r['site']}: {r['url']}")

# ──────────────────────────────────────────────
# Point d'entrée
# ──────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="OSINTool — Recherche de pseudonyme sur les réseaux sociaux",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Exemples:\n"
               "  python osintool.py johndoe\n"
               "  python osintool.py johndoe --csv --json -v\n"
               "  python osintool.py johndoe --site GitHub --site GitLab\n"
               "  python osintool.py johndoe --timeout 15 --threads 10\n"
    )
    parser.add_argument("username",           help="Pseudonyme à rechercher")
    parser.add_argument("--timeout",  "-t",   type=int,  default=10,    help="Timeout en secondes (défaut: 10)")
    parser.add_argument("--threads",  "-T",   type=int,  default=10,    help="Nombre de threads (défaut: 10)")
    parser.add_argument("--verbose",  "-v",   action="store_true",      help="Afficher tous les résultats (y compris non trouvés)")
    parser.add_argument("--txt",              action="store_true",      help="Exporter en .txt")
    parser.add_argument("--csv",              action="store_true",      help="Exporter en .csv")
    parser.add_argument("--json",             action="store_true",      help="Exporter en .json")
    parser.add_argument("--site",     "-s",   action="append", metavar="SITE", default=[], help="Limiter à certains sites (répétable)")
    parser.add_argument("--list-sites",       action="store_true",      help="Lister tous les sites supportés")

    args = parser.parse_args()

    if args.list_sites:
        print(Style.BRIGHT + "Sites supportés :")
        for name in sorted(SITES.keys()):
            print(f"  - {name}")
        sys.exit(0)

    # Filtrage des sites si --site est précisé
    sites = SITES
    if args.site:
        sites = {
            name: info for name, info in SITES.items()
            if name.lower() in [s.lower() for s in args.site]
        }
        if not sites:
            print(Fore.RED + f"[!] Aucun site trouvé parmi : {args.site}")
            sys.exit(1)

    # Lancement
    results = run_search(
        username=args.username,
        sites=sites,
        timeout=args.timeout,
        threads=min(args.threads, 20),
        verbose=args.verbose,
    )

    print_summary(results, args.username)

    # Exports
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = f"{args.username}_{ts}"
    if args.txt:  export_txt(results,  args.username, f"{base}.txt")
    if args.csv:  export_csv(results,  args.username, f"{base}.csv")
    if args.json: export_json(results, args.username, f"{base}.json")


if __name__ == "__main__":
    main()
