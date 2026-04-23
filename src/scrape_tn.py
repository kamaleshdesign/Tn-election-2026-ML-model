import json
import csv
import urllib.request
import re

def fetch_json_from_js(url, var_signature):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        content = response.read().decode('utf-8')
        # Find the first array or object assignment block
        content = re.sub(var_signature, '', content, count=1)
        # trim any trailing semicolons or whitespace
        content = content.strip().rstrip(';')
        return json.loads(content)

def main():
    print("Fetching Constituencies data...")
    constituencies_url = "https://tnelections2026.in/data/constituencies.js"
    constituencies_raw = fetch_json_from_js(constituencies_url, r'^const\s+[A-Za-z0-9_]+\s*=\s*')
    
    # lookup map
    const_map = {c['id']: c for c in constituencies_raw}

    print("Fetching Candidates data...")
    candidates_url = "https://tnelections2026.in/data/candidates_bundle.min.js"
    candidates_raw = fetch_json_from_js(candidates_url, r'^window\.[A-Za-z0-9_]+\s*=\s*')

    # Merge and write to CSV
    output_filename = "../data/tn_elections_2026_data.csv"
    
    if not candidates_raw:
        print("No candidates data found.")
        return
    
    # Fields for the CSV
    candidate_keys = list(candidates_raw[0].keys())
    # Add constituency info fields
    const_keys = ['constituency_name', 'district', 'electors', 'male_electors', 'female_electors', 'category', 'prevWinner']
    
    fieldnames = candidate_keys + const_keys

    with open(output_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for cand in candidates_raw:
            row = dict(cand)
            ac_no = cand.get('acNo')
            const_info = const_map.get(ac_no, {})
            
            row['constituency_name'] = const_info.get('name', '')
            row['district'] = const_info.get('district', '')
            row['electors'] = const_info.get('electors', '')
            row['male_electors'] = const_info.get('male', '')
            row['female_electors'] = const_info.get('female', '')
            row['category'] = const_info.get('category', '')
            row['prevWinner'] = const_info.get('prevWinner', '')
            
            writer.writerow(row)
            
    print(f"Successfully wrote {len(candidates_raw)} records to {output_filename}")

if __name__ == '__main__':
    main()
