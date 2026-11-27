import requests
import matplotlib.pyplot as plt

# Public API containing student performance records
API_URL = (
    "https://databasesample.com/mock/"
    "curriculum-mapping-and-alignment-tool/"
    "student_performances?_expand=student&_limit=200"
)

try:
    # Fetch student scores
    response = requests.get(API_URL, timeout=30)
    response.raise_for_status()

    records = response.json()

    if not records:
        raise ValueError("No student score records found.")

    # Extract student names and scores
    student_scores = {}

    for record in records:
        student = record.get("student") or {}
        name = student.get("full_name", f"Student {record['student_id']}")
        score = float(record["score"])

        student_scores.setdefault(name, []).append(score)

    # Calculate average score for each student
    student_names = list(student_scores.keys())

    average_scores = [
        sum(scores) / len(scores)
        for scores in student_scores.values()
    ]

    # Calculate overall average
    overall_average = sum(
        float(record["score"]) for record in records
    ) / len(records)

    print("Total records:", len(records))
    print(f"Overall Average Score: {overall_average:.2f}")

    print("\nStudent Average Scores:")
    for name, average in zip(student_names, average_scores):
        print(f"{name}: {average:.2f}")

    # Generate bar chart
    plt.figure(figsize=(12, 18))

    plt.barh(student_names, average_scores)

    plt.xlabel("Average Score")
    plt.ylabel("Students")
    plt.title("Average Test Scores by Student")

    plt.tight_layout()
    plt.savefig("student_scores.png", dpi=300, bbox_inches="tight")
    plt.show()

except requests.exceptions.RequestException as error:
    print("API request failed:", error)

except (ValueError, KeyError, TypeError) as error:
    print("Data processing error:", error)