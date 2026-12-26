
import pandas as pd
import re
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Locate internship dataset
project_folder = Path(__file__).resolve().parent.parent
file_path = project_folder / "internship_final.xlsx"


# Load internship dataset
def load_dataset():

    df = pd.read_excel(file_path)

    # Handle missing values
    for column in ["Role", "Skills", "Intern Type", "Location"]:
        df[column] = df[column].fillna("").astype(str)

    # Combine internship features
    df["combined_features"] = (
        df["Role"] + " " +
        df["Skills"] + " " +
        df["Intern Type"] + " " +
        df["Location"]
    )

    return df


# Extract minimum and maximum stipend values
def parse_stipend(value):

    numbers = re.findall(r"\d[\d,]*(?:\.\d+)?", str(value))

    numbers = [
        float(number.replace(",", ""))
        for number in numbers
    ]

    if not numbers:
        return None, None

    return min(numbers), max(numbers)


# Get available internship roles
def get_filter_options():

    df = load_dataset()

    roles = sorted(
        df["Role"].dropna().unique().tolist()
    )

    return roles


# Internship recommendation using TF-IDF and Cosine Similarity
def recommend_internships(
    student_skills,
    top_n=10,
    location=None,
    role=None,
    min_stipend=None,
    max_stipend=None
):

    df = load_dataset()

    # TF-IDF vectorization
    vectorizer = TfidfVectorizer(stop_words="english")

    internship_vectors = vectorizer.fit_transform(
        df["combined_features"]
    )

    student_vector = vectorizer.transform(
        [student_skills]
    )

    # Calculate cosine similarity
    similarity_scores = cosine_similarity(
        student_vector,
        internship_vectors
    ).flatten()

    df["Similarity Score"] = similarity_scores * 100

    # Location filter
    if location and location.strip():

        df = df[
            df["Location"].str.contains(
                re.escape(location.strip()),
                case=False,
                na=False
            )
        ]

    # Role filter
    if role and role.strip():

        df = df[
            df["Role"].str.casefold() == role.strip().casefold()
        ]

    # Stipend filter
    if min_stipend is not None or max_stipend is not None:

        lower_limit = (
            float(min_stipend)
            if min_stipend not in (None, "")
            else 0
        )

        upper_limit = (
            float(max_stipend)
            if max_stipend not in (None, "")
            else float("inf")
        )

        stipend_matches = df["Stipend"].apply(
            lambda value: (
                (lambda bounds:
                    bounds[0] is not None
                    and bounds[1] >= lower_limit
                    and bounds[0] <= upper_limit
                )(parse_stipend(value))
            )
        )

        df = df[stipend_matches]

    # Sort by similarity score
    recommendations = df.sort_values(
        by="Similarity Score",
        ascending=False
    ).head(top_n)

    # Select output columns
    result = recommendations[
        [
            "Role",
            "Company Name",
            "Location",
            "Duration",
            "Stipend",
            "Skills",
            "Similarity Score",
            "Website Link"
        ]
    ].copy()

    result["Similarity Score"] = (
        result["Similarity Score"]
    ).round(2)

    return result


# Test recommendation system
if __name__ == "__main__":

    student_skills = "Python, Machine Learning, Data Science, SQL"

    results = recommend_internships(student_skills)

    print("\n===== INTERNSHIP RECOMMENDATIONS =====")
    print(results.to_string(index=False))

    print("\nRecommendation system working successfully!")
