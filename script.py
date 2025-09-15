import requests
import os
import csv
from dotenv import load_dotenv
load_dotenv()

POLYGON_API_KEY = os.getenv("POLYGON_API_KEY")

LIMIT = 1000
url = f"https://api.polygon.io/v3/reference/tickers?market=stocks&active=true&order=asc&limit={LIMIT}&sort=ticker&apiKey={POLYGON_API_KEY}"

response = requests.get(url)
tickers = []

# Check if the first request was successful
if not response.ok:
    print(f"Initial request failed with status code {response.status_code}")
    print(response.json())
    exit()

data = response.json()

if 'results' in data:
    for ticker in data['results']:
        tickers.append(ticker)
else:
    print("No results found in the initial response.")
    print(data)
    exit()

while 'next_url' in data:
    print('requesting next page', data['next_url'])
    # The API key needs to be appended to the next_url
    response = requests.get(data['next_url'] + f"&apiKey={POLYGON_API_KEY}")

    # Check if the request for the next page was successful
    if not response.ok:
        print(f"Request for next page failed with status code {response.status_code}")
        print(response.json())
        break

    data = response.json()
    
    # Check if 'results' exists in the response from the next page
    if 'results' in data:
        for ticker in data['results']:
            tickers.append(ticker)
    else:
        print("No results found in next page's response.")
        print(data)
        break

print(f"Found a total of {len(tickers)} tickers.")


fieldnames = list(tickers[0].keys()) if tickers else []
output_csv = 'tickers.csv'

with open(output_csv, mode='w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for t in tickers:
        row = {key: t.get(key, '') for key in fieldnames}
        writer.writerow(row)

print(f"Wrote {len(tickers)} rows to {output_csv}")