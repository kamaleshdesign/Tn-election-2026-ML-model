import pandas as pd
import numpy as np

def format_data():
    df = pd.read_csv('../data/tn_elections_2026_data.csv')
    
    # Calculate Total candidates per constituency
    total_cand = df.groupby(['acNo', 'constituency_name']).size().reset_index(name='Total')
    
    # Filter for the major alliances shown in the image
    major_alliances = ['spa', 'nda', 'tvk', 'ntk']
    
    # Create pivot tables for Candidate Name and Party for each alliance
    # Since there should be exactly one candidate per major alliance per constituency, we use 'first'
    
    pivot_name = df[df['alliance'].isin(major_alliances)].pivot_table(
        index=['acNo', 'constituency_name'],
        columns='alliance',
        values='name',
        aggfunc='first'
    ).reset_index()
    
    pivot_party = df[df['alliance'].isin(major_alliances)].pivot_table(
        index=['acNo', 'constituency_name'],
        columns='alliance',
        values='party',
        aggfunc='first'
    ).reset_index()
    
    # Merge the data
    result = pd.merge(total_cand, pivot_name, on=['acNo', 'constituency_name'], how='left')
    
    # Rename the alliance columns for names
    result.rename(columns={
        'spa': 'SPA_DMK+_Candidate',
        'nda': 'NDA_ADMK+_Candidate',
        'tvk': 'TVK_Candidate',
        'ntk': 'NTK_Candidate'
    }, inplace=True)
    
    result = pd.merge(result, pivot_party, on=['acNo', 'constituency_name'], how='left')
    
    # Rename the alliance columns for parties
    result.rename(columns={
        'spa': 'SPA_DMK+_Party',
        'nda': 'NDA_ADMK+_Party',
        'tvk': 'TVK_Party',
        'ntk': 'NTK_Party'
    }, inplace=True)
    
    # Reorder columns to match the requested format closely
    final_cols = [
        'acNo', 'constituency_name', 'Total',
        'SPA_DMK+_Candidate', 'SPA_DMK+_Party',
        'NDA_ADMK+_Candidate', 'NDA_ADMK+_Party',
        'TVK_Candidate', 'TVK_Party',
        'NTK_Candidate', 'NTK_Party'
    ]
    
    # Add any missing columns just in case
    for col in final_cols:
        if col not in result.columns:
            result[col] = ''
            
    result = result[final_cols]
    
    # Sort by AC No
    result = result.sort_values('acNo')
    
    # Save to CSV
    output_filename = 'tn_elections_formatted_candidates.csv'
    result.to_csv(output_filename, index=False)
    print(f"Data formatted and saved to {output_filename}")

if __name__ == '__main__':
    format_data()
