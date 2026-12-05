import argparse
from collections import Counter, defaultdict
from urllib.parse import urlsplit


def read_log(lines):
    visits = defaultdict(Counter)
    denied = defaultdict(Counter)
    for line in lines:
        fields = line.split()
        if len(fields) < 10:
            continue
        result, method, target, user = fields[3], fields[5], fields[6], fields[7]
        try:
            address = target if "://" in target else f"//{target}"
            site = urlsplit(address).hostname
        except ValueError:
            continue
        if site is None:
            continue
        verdict, _, status = result.partition("/")
        account = "(sin autenticar)" if user == "-" else user
        if verdict == "TCP_DENIED" or status in {"403", "407"}:
            denied[account][site] += 1
        elif user != "-" and method != "-" and status.isdigit() and 200 <= int(status) < 400:
            visits[account][site] += 1
    return visits, denied


def main():
    parser = argparse.ArgumentParser(description="Resume el access.log nativo de Squid.")
    parser.add_argument("registro")
    parser.add_argument("--limite", type=int, default=10)
    args = parser.parse_args()
    if args.limite < 1:
        parser.error("--limite debe ser positivo")
    try:
        with open(args.registro, encoding="utf-8", errors="replace") as log:
            visits, denied = read_log(log)
    except OSError as error:
        parser.error(str(error))

    for user in sorted(visits.keys() | denied.keys()):
        print(f"\n{user}")
        print("  Sitios con más solicitudes permitidas")
        for site, count in visits[user].most_common(args.limite):
            print(f"    {count:>6}  {site}")
        print("  Solicitudes denegadas por sitio")
        for site, count in denied[user].most_common():
            print(f"    {count:>6}  {site}")


if __name__ == "__main__":
    main()
