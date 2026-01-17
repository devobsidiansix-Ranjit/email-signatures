import csv
import re
from pathlib import Path

SRC = Path(__file__).parent / 'signature.html'
OUT_DIR = Path(__file__).parent / 'generated'
NAMES_FILE = Path(__file__).parent / 'names.txt'
CONTACTS_FILE = Path(__file__).parent / 'contacts.csv'


def slug(name: str) -> str:
    s = name.strip().lower()
    s = re.sub(r"[^a-z0-9]+", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    return s or 'unknown'


def detect_defaults(src_text: str):
    defaults = {}
    defaults['name'] = 'Shyam Bajaj'
    defaults['title'] = 'Director'

    m = re.search(r'mailto:([^"\'>\s]+)', src_text, flags=re.I)
    if m:
        defaults['email'] = m.group(1)
    else:
        m2 = re.search(r'([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})', src_text)
        defaults['email'] = m2.group(1) if m2 else ''

    m = re.search(r'tel:([^"\'>\s]+)', src_text, flags=re.I)
    if m:
        defaults['phone'] = m.group(1)
    else:
        m2 = re.search(r'((?:\+?\d[\d\s().-]{6,}\d))', src_text)
        defaults['phone'] = m2.group(1).strip() if m2 else ''

    return defaults


def read_contacts():
    if CONTACTS_FILE.exists():
        with CONTACTS_FILE.open(newline='', encoding='utf-8') as fh:
            reader = csv.DictReader(fh)
            contacts = [row for row in reader if row.get('name')]
            return contacts

    if NAMES_FILE.exists():
        return [{'name': line.strip()} for line in NAMES_FILE.read_text(encoding='utf-8').splitlines() if line.strip()]

    return []


def replace_values(src_text: str, defaults: dict, contact: dict) -> str:
    out = src_text
    name = contact.get('name') or ''
    title = contact.get('title') or ''
    email = contact.get('email') or ''
    phone = contact.get('phone') or ''

    if defaults.get('name') and name:
        out = out.replace(defaults['name'], name)

    if defaults.get('title') and title:
        out = out.replace(defaults['title'], title)

    if email:
        if defaults.get('email'):
            out = re.sub(r'(mailto:)'+re.escape(defaults['email']), r'\1'+email, out, flags=re.I)
            out = out.replace(defaults['email'], email)
        else:
            out = re.sub(r'mailto:[^"\'>\s]+', 'mailto:'+email, out, flags=re.I)
            out = re.sub(r'([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})', email, out)

    if phone:
        if defaults.get('phone'):
            out = re.sub(r'(tel:)'+re.escape(defaults['phone']), r'\1'+phone, out, flags=re.I)
            out = out.replace(defaults['phone'], phone)
        else:
            out = re.sub(r'tel:[^"\'>\s]+', 'tel:'+phone, out, flags=re.I)
            out = re.sub(r'((?:\+?\d[\d\s().-]{6,}\d))', phone, out)

    return out


def main():
    if not SRC.exists():
        print(f"Source file not found: {SRC}")
        return

    contacts = read_contacts()
    if not contacts:
        print(f"No contacts found. Create {CONTACTS_FILE} or {NAMES_FILE}.")
        return

    OUT_DIR.mkdir(exist_ok=True)
    src_text = SRC.read_text(encoding='utf-8')
    defaults = detect_defaults(src_text)

    for i, contact in enumerate(contacts, start=1):
        out_text = replace_values(src_text, defaults, contact)
        base = contact.get('name') or f'contact_{i}'
        filename = f"signature_{i:02d}_{slug(base)}.html"
        out_path = OUT_DIR / filename
        out_path.write_text(out_text, encoding='utf-8')
        print(f"Wrote: {out_path}")

    print("Done. Generated signatures are in the 'generated' folder.")


if __name__ == '__main__':
    main()
