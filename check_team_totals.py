#!/usr/bin/env python3
"""
Check if team totals are balanced (should equal number_of_students * 100)
"""

import csv
from collections import defaultdict

def check_team_balance(csv_file):
    """
    Check if each team's total equals students * 100
    """
    # Read original data
    teams_original = defaultdict(list)
    teams_adjusted = defaultdict(list)
    
    with open('/Users/snehas/Downloads/CS3244-2025_Final Project Feedback_result (1).csv', 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        
        for row in reader:
            if row and row[0] == 'Team':
                break
        
        for row in reader:
            if not row or (row[0] == 'Team' and len(row) > 3 and row[1] == "Giver's Name"):
                break
            
            if row and row[0].isdigit():
                team = row[0]
                average_points = float(row[4]) if row[4] else 0.0
                teams_original[team].append(average_points)
    
    # Read adjusted data
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)  # Skip header
        
        for row in reader:
            team = row[0]
            adjusted_score = float(row[5])
            teams_adjusted[team].append(adjusted_score)
    
    print(f"\n{'='*100}")
    print(f"TEAM BALANCE CHECK")
    print(f"{'='*100}\n")
    print(f"{'Team':<6} {'Students':<10} {'Original Total':<18} {'Adjusted Total':<18} {'Expected':<12} {'Balanced?':<10}")
    print(f"{'-'*100}")
    
    unbalanced_teams = []
    
    for team in sorted(teams_original.keys(), key=int):
        num_students = len(teams_original[team])
        original_total = sum(teams_original[team])
        adjusted_total = sum(teams_adjusted[team])
        expected_total = num_students * 100
        is_balanced = abs(adjusted_total - expected_total) < 0.01
        
        status = "✓ Yes" if is_balanced else "✗ NO"
        
        print(f"{team:<6} {num_students:<10} {original_total:<18.2f} {adjusted_total:<18.2f} {expected_total:<12.2f} {status:<10}")
        
        if not is_balanced:
            unbalanced_teams.append((team, num_students, adjusted_total, expected_total))
    
    print(f"{'-'*100}\n")
    
    if unbalanced_teams:
        print(f"⚠️  WARNING: {len(unbalanced_teams)} teams are NOT balanced!")
        print(f"\nThe current logic does NOT maintain team balance.")
        print(f"Adjustments need to be normalized within each team.\n")
    else:
        print(f"✓ All teams are balanced!\n")
    
    return len(unbalanced_teams) > 0

if __name__ == '__main__':
    needs_fix = check_team_balance('/Users/snehas/Downloads/student_scores_adjusted.csv')
    
    if needs_fix:
        print("=" * 100)
        print("SOLUTION: Need to normalize scores WITHIN each team to maintain balance.")
        print("=" * 100)
