#!/usr/bin/env python3
"""
Populate the 'weightage' column in the Group Project Scores Excel file
with 'Adjusted Score (out of 100)' from student_scores_final.csv
"""

import pandas as pd
import sys

def populate_weightage():
    """
    Read the student_scores_final.csv and populate the weightage column
    in the Group Project Scores Excel file.
    """
    # File paths
    csv_file = 'student_scores_final.csv'
    excel_file = 'Group Project Scores.xlsx'
    
    try:
        # Read the CSV file with adjusted scores
        print(f"Reading {csv_file}...")
        scores_df = pd.read_csv(csv_file)
        
        # Read the Excel file
        print(f"Reading {excel_file}...")
        excel_df = pd.read_excel(excel_file)
        
        # Display initial structure
        print(f"\nExcel columns: {excel_df.columns.tolist()}")
        print(f"CSV columns: {scores_df.columns.tolist()}")
        
        # Create a mapping from email to adjusted score
        email_to_score = dict(zip(scores_df['Email'], scores_df['Adjusted Score (out of 100)']))
        
        print(f"\nCreated mapping for {len(email_to_score)} students")
        
        # Check if 'weightage' column exists, if not create it
        if 'weightage' not in excel_df.columns:
            excel_df['weightage'] = None
            print("Created 'weightage' column")
        
        # Populate the weightage column
        # Try to find the email column (could be 'Email' or 'user_email')
        email_column = None
        for col in ['user_email', 'Email', 'email']:
            if col in excel_df.columns:
                email_column = col
                break
        
        if email_column:
            excel_df['weightage'] = excel_df[email_column].map(email_to_score)
            matched = excel_df['weightage'].notna().sum()
            print(f"\nMatched {matched} students out of {len(excel_df)} using column '{email_column}'")
        else:
            print("\nError: Email column not found in Excel file")
            print(f"Available columns: {excel_df.columns.tolist()}")
            return
        
        # Save the updated Excel file
        print(f"\nSaving updated file to {excel_file}...")
        excel_df.to_excel(excel_file, index=False)
        
        print("\n✓ Successfully populated weightage column!")
        
        # Display summary
        print(f"\nSummary:")
        print(f"  Total students in Excel: {len(excel_df)}")
        print(f"  Students with weightage: {excel_df['weightage'].notna().sum()}")
        print(f"  Students without weightage: {excel_df['weightage'].isna().sum()}")
        
        # Show sample of updated data
        print(f"\nSample of updated data:")
        if email_column:
            print(excel_df[[email_column, 'weightage']].head(10).to_string(index=False))
        
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    populate_weightage()
