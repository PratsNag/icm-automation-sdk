import os
import sys
from time import sleep
from urllib.parse import parse_qsl, urlsplit, urlunsplit

import requests
from dotenv import load_dotenv

from describe_summary import describe_incident, format_date

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=True)

COLUMNS = [
    ("Id", 10),
    ("Severity", 8),
    ("State", 10),
    ("CreatedDate", 20),
    ("ContactAlias", 15),
    ("Title", 80),
]


class ICMFetcher:
    def __init__(self, uri, bearer_token):
        parts = urlsplit(uri)
        self.base_uri = urlunsplit(parts._replace(query=""))
        self.params = [
            (key, value)
            for key, value in parse_qsl(parts.query, keep_blank_values=True)
            if key not in ("$skip", "$top")
        ]
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {bearer_token}",
                "Content-Type": "application/json",
            }
        )

    def fetch_all_incidents(self, page_size=100, max_incidents=150):
        if page_size <= 0 or max_incidents <= 0:
            raise ValueError("page_size and max_incidents must be positive")
        all_incidents = []
        while len(all_incidents) < max_incidents:
            top = min(page_size, max_incidents - len(all_incidents))
            response = self.session.get(
                self.base_uri,
                params=self.params + [("$skip", len(all_incidents)), ("$top", top)],
                timeout=30,
            )
            response.raise_for_status()
            try:
                data = response.json()
            except requests.exceptions.JSONDecodeError as error:
                raise RuntimeError(
                    f"IcM returned invalid or empty JSON: HTTP {response.status_code}, "
                    f"Content-Type={response.headers.get('Content-Type', 'unknown')}, "
                    f"body length={len(response.content)} bytes, "
                    f"redirected={bool(response.history)}. "
                    "Check HB_ICM_URI and whether ICM_BEARER_TOKEN has expired."
                ) from error
            page = data.get("value", [])
            if not page:
                break
            all_incidents.extend(page[:top])
        print(f"Total incidents fetched: {len(all_incidents)}")
        return all_incidents


if __name__ == "__main__":
    fetcher = ICMFetcher(os.getenv("HB_ICM_URI"), os.getenv("ICM_BEARER_TOKEN"))
    if len(sys.argv) > 1:
        incident_id = int(sys.argv[1])
        fetcher.params = [
            (key, value) for key, value in fetcher.params if key != "$filter"
        ] + [("$filter", f"Id eq {incident_id}")]
    incidents = fetcher.fetch_all_incidents()

    header = " | ".join(name.ljust(width) for name, width in COLUMNS)
    print(f"\n{header}\n{'-' * len(header)}")
    for incident in incidents:
        row = []
        for name, width in COLUMNS:
            value = (
                format_date(incident.get(name))
                if name == "CreatedDate"
                else str(incident.get(name) or "")
            )
            if len(value) > width:
                value = value[: width - 3] + "..."
            row.append(value.ljust(width))
        print(" | ".join(row))

    for index, incident in enumerate(incidents):
        if index:
            sleep(5)
        describe_incident(fetcher.session, incident)
