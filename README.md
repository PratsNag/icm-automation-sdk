# IcM Automation SDK

A small Python utility for fetching IcM incidents and printing a summary table.

## Requirements

- Python 3
- An IcM query URI and a valid bearer token

Install the Python dependencies:

```bash
python -m pip install requests python-dotenv
```

## Configuration

Create a `.env` file beside `fetch_icms.py` with the following variables:

```dotenv
HB_ICM_URI="https://your-icm-query-uri"
ICM_BEARER_TOKEN="your-bearer-token"
```

Keep credentials private; do not commit a `.env` file containing real secrets.

## Run

From the project directory, run:

```bash
python main.py
```

`main.py` invokes `fetch_icms.py`, which fetches up to 150 incidents in pages of
up to 100 and prints selected incident fields. HTTP and authentication errors
are reported by the fetcher.
