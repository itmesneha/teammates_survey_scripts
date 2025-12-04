# Teammates Score Processing

This project processes peer feedback data and calculates adjusted student scores for team projects.

## Files

- **`calculate_student_scores.py`** - Calculates adjusted student scores based on peer feedback
- **`check_team_totals.py`** - Verifies that team totals are balanced (should equal number_of_students × 100)
- **`populate_weightage.py`** - Populates the weightage column in the Group Project Scores Excel file
- **`student_scores_final.csv`** - Final output containing adjusted scores for all students
- **`Group Project Scores.xlsx`** - Excel file with student data and weightage column

## Input File Formats

### Peer Feedback CSV (for calculate_student_scores.py)
Expected file: `CS3244-2025_Final Project Feedback_result (1).csv`

The CSV should contain two main sections:

**Section 1: Summary Statistics**
```
Team,Student Name,Email,Total Points,Average Points
17,John Doe,e0123456@u.nus.edu,500,100.00
```

**Section 2: Detailed Feedback** (starts with header row)
```
Team,Giver's Name,Giver's Email,Recipient's Team,Recipient's Name,Recipient's Email,Points Given
17,Jane Smith,e0234567@u.nus.edu,17,John Doe,e0123456@u.nus.edu,105
```

### Group Project Scores Excel (for populate_weightage.py)
Expected file: `Group Project Scores.xlsx`

Required columns:
- `user_email` - Student email addresses (used for matching)
- `weightage` - Column to be populated with adjusted scores
- Other columns: `group_id`, `group_name`, `user_id`, `user_name`, `user_sis_id`, `user_integration_id`

## Setup

1. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install required packages:
```bash
pip install pandas openpyxl
```

## Usage

### Calculate Student Scores
Processes peer feedback and calculates adjusted scores:
```bash
python calculate_student_scores.py
```

This generates `student_scores_final.csv` with the following columns:
- Team
- Student Name
- Email
- Original Average
- Deviation from 100
- Adjusted Score (out of 100)
- Status

### Check Team Balance
Verifies that team totals are properly balanced:
```bash
python check_team_totals.py
```

### Populate Weightage Column
Transfers adjusted scores from CSV to Excel file:
```bash
python populate_weightage.py
```

This reads `student_scores_final.csv` and populates the `weightage` column in `Group Project Scores.xlsx` by matching students via email addresses.

## Output

The final `student_scores_final.csv` contains 214 students across 37 teams with:
- **Above Expected**: Students performing above team average
- **At Expected Level**: Students performing at expected level (100)
- **Below Expected**: Students performing below team average

The adjusted scores maintain team balance while reflecting individual contribution levels based on peer feedback.
