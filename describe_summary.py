import html
import re
import textwrap

DESCRIPTION_URI = "https://prod.microsofticm.com/api2/user/incidentapi/incidents/{}/getdescriptionentries"


def format_date(value):
    return str(value or "")[:19].replace("T", " ")


def html_to_text(text):
    text = re.sub(r"<(script|style)\b.*?</\1>", "", text, flags=re.I | re.S)
    text = re.sub(r"<\s*li\b[^>]*>", "\n- ", text, flags=re.I)
    text = re.sub(r"<\s*(br|/p|/div|/li|/tr|/h\d)\b[^>]*>", "\n", text, flags=re.I)
    text = html.unescape(re.sub(r"<[^>]+>", "", text)).replace("\xa0", " ")
    # IcM stores "&params=" in Geneva links already decoded as the "&para" entity.
    text = text.replace("\xb6ms=", "&params=")
    text = "\n".join(line.rstrip() for line in text.splitlines())
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def fetch_description(session, incident_id):
    response = session.get(DESCRIPTION_URI.format(incident_id), params={"$top": 100, "$skip": 0}, timeout=30)
    response.raise_for_status()
    return sorted(response.json().get("Items", []), key=lambda entry: entry.get("Date") or "")


def describe_incident(session, incident):
    print("\n" + "=" * 100)
    print(
        f"{incident.get('Id')} | Sev {incident.get('Severity')} | {incident.get('State')} | "
        f"{format_date(incident.get('CreatedDate'))} | {incident.get('ContactAlias') or 'unassigned'}"
    )
    print(incident.get("Title") or "")
    print("=" * 100)
    for entry in fetch_description(session, incident["Id"]):
        text = entry.get("Text") or ""
        if entry.get("IsHtml") or re.search(r"<[a-z/][^>]*>", text, re.I):
            text = html_to_text(text)
        author = entry.get("SubmittedByDisplayName") or entry.get("SubmittedBy")
        print(f"\n[{format_date(entry.get('Date'))}] {author}")
        for line in text.splitlines():
            indent = "    " + line[: len(line) - len(line.lstrip())]
            print(textwrap.fill(
                line.strip(), width=100, initial_indent=indent, subsequent_indent=indent,
                break_long_words=False, break_on_hyphens=False,
            ) if line else "")