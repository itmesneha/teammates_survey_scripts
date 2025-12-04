#!/usr/bin/env python3
"""
Calculate adjusted student scores based on peer feedback.
Only applies adjustments if deviation from 100 is more than 10%.
"""

import csv
import sys

def get_individual_ratings(csv_file, team, email):
    """
    Get individual ratings for a specific student from their teammates.
    Returns list of ratings received from others.
    """
    ratings = []
    
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        
        # Find the detailed feedback section
        found_feedback = False
        for row in reader:
            if row and len(row) > 3 and row[0] == 'Team' and row[1] == "Giver's Name":
                found_feedback = True
                break
        
        if found_feedback:
            for row in reader:
                if not row or len(row) < 7:
                    continue
                # Check if this row is feedback for our target student
                # row[3] = Recipient's Team, row[5] = Recipient's Email, row[2] = Giver's Email
                if (row[3] == team and row[5] == email and 
                    row[2] != email):  # Exclude self-rating
                    try:
                        rating = float(row[6]) if row[6] and row[6] != 'No Response' else None
                        if rating is not None:
                            ratings.append(rating)
                    except (ValueError, IndexError):
                        pass
    
    return ratings

def process_feedback_data(csv_file):
    """
    Process the feedback CSV and calculate adjusted scores for all students.
    Maintains team balance by normalizing within each team.
    Groups students within 10% of each other and ensures low scores require
    confirmation from at least 2 teammates.
    """
    from collections import defaultdict
    
    # First pass: collect all students grouped by team
    teams = defaultdict(list)
    
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        
        # Skip header rows until we find the summary statistics section
        for row in reader:
            if row and row[0] == 'Team':
                break
        
        # Now read the student data
        for row in reader:
            if not row or row[0] == 'Team' and len(row) > 3 and row[1] == "Giver's Name":
                break
            
            if row and row[0].isdigit():
                team = row[0]
                name = row[1]
                email = row[2]
                total_points = row[3]
                average_points = float(row[4]) if row[4] else 0.0
                
                teams[team].append({
                    'team': team,
                    'name': name,
                    'email': email,
                    'average_points': average_points,
                })
    
    # Second pass: cluster students within 10 points and validate low scores
    students = []
    
    for team, team_members in teams.items():
        num_members = len(team_members)
        target_total = num_members * 100
        
        # Assign preliminary scores: only adjust if deviation from 100 is > 10
        preliminary_scores = []
        member_to_prelim = {}
        
        for member in team_members:
            avg = member['average_points']
            deviation_from_100 = abs(avg - 100)
            
            # Only adjust if deviation is > 10 from 100
            if deviation_from_100 > 10:
                # For low scores, validate with individual ratings
                if avg < 90:
                    individual_ratings = get_individual_ratings(csv_file, team, member['email'])
                    low_ratings_count = sum(1 for r in individual_ratings if r < 90)
                    
                    # If fewer than 2 teammates rated low, set to 100
                    if low_ratings_count < 2:
                        prelim_score = 100.0
                    else:
                        prelim_score = avg
                else:
                    # Keep the original score for high performers
                    prelim_score = avg
            else:
                # Within 90-110 range: set to 100
                prelim_score = 100.0
            
            member_to_prelim[member['email']] = prelim_score
            preliminary_scores.append(prelim_score)
        
        # Calculate normalization factor to maintain team balance
        current_total = sum(preliminary_scores)
        
        if current_total > 0:
            normalization_factor = target_total / current_total
        else:
            normalization_factor = 1.0
        
        # Apply normalization and create final student records
        for i, member in enumerate(team_members):
            adjusted_score = preliminary_scores[i] * normalization_factor
            deviation = member['average_points'] - 100
            
            students.append({
                'team': member['team'],
                'name': member['name'],
                'email': member['email'],
                'average_points': member['average_points'],
                'adjusted_score': round(adjusted_score, 2),
                'deviation': deviation
            })
    
    return students

def write_results(students, output_file):
    """
    Write the results to a CSV file.
    """
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # Write header
        writer.writerow([
            'Team',
            'Student Name',
            'Email',
            'Original Average',
            'Deviation from 100',
            'Adjusted Score (out of 100)',
            'Status'
        ])
        
        # Write student data
        for student in students:
            # Determine status
            if student['adjusted_score'] > 100:
                status = 'Above Expected'
            elif student['adjusted_score'] < 100:
                status = 'Below Expected'
            else:
                status = 'At Expected Level'
            
            writer.writerow([
                student['team'],
                student['name'],
                student['email'],
                f"{student['average_points']:.2f}",
                f"{student['deviation']:+.2f}",
                f"{student['adjusted_score']:.2f}",
                status
            ])

def print_summary(students):
    """
    Print a summary of the results.
    """
    print(f"\n{'='*80}")
    print(f"STUDENT PERFORMANCE SUMMARY")
    print(f"{'='*80}\n")
    
    above_expected = [s for s in students if s['adjusted_score'] > 100]
    at_expected = [s for s in students if s['adjusted_score'] == 100]
    below_expected = [s for s in students if s['adjusted_score'] < 100]
    
    print(f"Total Students: {len(students)}")
    print(f"Above Expected (>110 avg): {len(above_expected)}")
    print(f"At Expected Level (90-110 avg): {len(at_expected)}")
    print(f"Below Expected (<90 avg): {len(below_expected)}")
    print()
    
    if above_expected:
        print(f"\n{'─'*80}")
        print("TOP PERFORMERS (Adjusted Score > 100):")
        print(f"{'─'*80}")
        above_expected.sort(key=lambda x: x['adjusted_score'], reverse=True)
        for s in above_expected[:10]:  # Show top 10
            print(f"  Team {s['team']:>2} | {s['name']:<40} | Score: {s['adjusted_score']:.1f}")
    
    if below_expected:
        print(f"\n{'─'*80}")
        print("STUDENTS NEEDING ATTENTION (Adjusted Score < 100):")
        print(f"{'─'*80}")
        below_expected.sort(key=lambda x: x['adjusted_score'])
        for s in below_expected[:10]:  # Show bottom 10
            print(f"  Team {s['team']:>2} | {s['name']:<40} | Score: {s['adjusted_score']:.1f}")
    
    print(f"\n{'='*80}\n")

def main():
    input_file = '/Users/snehas/Downloads/CS3244-2025_Final Project Feedback_result (1).csv'
    output_file = '/Users/snehas/Downloads/student_scores_final.csv'
    
    print("Processing peer feedback data...")
    students = process_feedback_data(input_file)
    
    print(f"Processed {len(students)} students.")
    
    # Write results to CSV
    write_results(students, output_file)
    print(f"\nResults written to: {output_file}")
    
    # Print summary
    print_summary(students)

if __name__ == '__main__':
    main()
