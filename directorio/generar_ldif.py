import argparse
import base64
import csv
import re

GROUPS = {"ventas": 10000, "finanzas": 10001, "ti": 10002, "externos": 10003}
FIELDS = {"uid", "nombre", "apellido", "uid_number", "grupo"}


def record(attributes):
    lines = []
    for key, value in attributes:
        if value[0] in " :<" or value[-1] == " " or any(
            not 32 <= ord(char) <= 126 for char in value
        ):
            encoded = base64.b64encode(value.encode("utf-8")).decode("ascii")
            lines.append(f"{key}:: {encoded}")
        else:
            lines.append(f"{key}: {value}")
    return "\n".join(lines)


def load_users(path):
    users = []
    seen_names = set()
    seen_ids = set()
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if set(reader.fieldnames or []) != FIELDS:
            raise ValueError("Columnas esperadas: uid,nombre,apellido,uid_number,grupo")
        for line, row in enumerate(reader, 2):
            if None in row or not all(row.values()):
                raise ValueError(f"Fila {line}: se requieren todos los campos")
            uid, first, last, raw_id, group = (
                row[field].strip() for field in ("uid", "nombre", "apellido", "uid_number", "grupo")
            )
            if not re.fullmatch(r"[a-z_][a-z0-9_-]*(?:\.[a-z0-9_-]+)*", uid) or len(uid) > 32 or not first or not last:
                raise ValueError(f"Fila {line}: datos del usuario inválidos")
            if group not in GROUPS or not re.fullmatch(r"[0-9]{1,10}", raw_id):
                raise ValueError(f"Fila {line}: grupo o UID numérico inválido")
            number = int(raw_id)
            if not 10000 <= number <= 2147483647 or uid in seen_names or number in seen_ids:
                raise ValueError(f"Fila {line}: UID fuera de rango o duplicado")
            seen_names.add(uid)
            seen_ids.add(number)
            users.append((uid, first, last, number, group))
    if not users:
        raise ValueError("El CSV está vacío")
    return users


def main():
    parser = argparse.ArgumentParser(description="Genera LDIF para OpenLDAP a partir de un CSV.")
    parser.add_argument("csv")
    parser.add_argument("apellido", help="Primera etiqueta del dominio apellido.arali.test")
    args = parser.parse_args()
    label = args.apellido.lower()
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label):
        parser.error("El apellido debe ser una etiqueta DNS válida")
    try:
        users = load_users(args.csv)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    base = f"dc={label},dc=arali,dc=test"
    entries = [[("dn", base), ("objectClass", "top"), ("objectClass", "dcObject"),
                ("objectClass", "organization"), ("dc", label), ("o", "Arali Logistica")]]
    for unit in ("usuarios", "grupos"):
        entries.append([("dn", f"ou={unit},{base}"), ("objectClass", "organizationalUnit"),
                        ("ou", unit)])
    for group, gid in GROUPS.items():
        entries.append([("dn", f"cn={group},ou=grupos,{base}"), ("objectClass", "posixGroup"),
                        ("cn", group), ("gidNumber", str(gid))])
    for uid, first, last, number, group in users:
        entries.append([
            ("dn", f"uid={uid},ou=usuarios,{base}"), ("objectClass", "inetOrgPerson"),
            ("objectClass", "posixAccount"), ("objectClass", "shadowAccount"),
            ("uid", uid), ("cn", f"{first} {last}"), ("givenName", first), ("sn", last),
            ("uidNumber", str(number)), ("gidNumber", str(GROUPS[group])),
            ("homeDirectory", f"/home/{uid}"), ("loginShell", "/bin/bash"),
        ])
    print("\n\n".join(record(entry) for entry in entries), end="\n\n")


if __name__ == "__main__":
    main()
