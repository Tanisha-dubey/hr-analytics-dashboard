
import pandas as pd
import numpy as np

np.random.seed(42)

n = 1000

departments = ["Sales", "Research & Development", "Human Resources"]
roles = [
    "Sales Executive", "Research Scientist", "Laboratory Technician",
    "Manufacturing Director", "Healthcare Representative",
    "Manager", "Sales Representative", "Research Director", "Human Resources"
]
genders = ["Male", "Female"]
travel = ["Travel_Rarely", "Travel_Frequently", "Non-Travel"]
overtime = ["Yes", "No"]
marital = ["Single", "Married", "Divorced"]
education_fields = ["Life Sciences", "Medical", "Marketing", "Technical Degree", "Human Resources", "Other"]

df = pd.DataFrame({
    "EmployeeNumber": np.arange(10000, 10000+n),
    "Age": np.random.randint(18, 61, n),
    "Attrition": np.random.choice(["Yes", "No"], n, p=[0.16, 0.84]),
    "BusinessTravel": np.random.choice(travel, n, p=[0.72, 0.18, 0.10]),
    "Department": np.random.choice(departments, n, p=[0.30, 0.65, 0.05]),
    "Education": np.random.randint(1, 6, n),
    "EducationField": np.random.choice(education_fields, n),
    "Gender": np.random.choice(genders, n),
    "JobLevel": np.random.randint(1, 6, n),
    "JobRole": np.random.choice(roles, n),
    "MonthlyIncome": np.random.randint(1500, 20000, n),
    "OverTime": np.random.choice(overtime, n, p=[0.28, 0.72]),
    "YearsAtCompany": np.random.randint(0, 41, n),
    "YearsInCurrentRole": np.random.randint(0, 19, n),
    "YearsSinceLastPromotion": np.random.randint(0, 16, n),
    "JobSatisfaction": np.random.randint(1, 5, n),
    "EnvironmentSatisfaction": np.random.randint(1, 5, n),
    "WorkLifeBalance": np.random.randint(1, 5, n),
    "MaritalStatus": np.random.choice(marital, n),
    "DistanceFromHome": np.random.randint(1, 30, n),
    "PerformanceRating": np.random.choice([3, 4], n, p=[0.85, 0.15]),
})

# Add a little business logic so the sample data is more realistic.
risk = (
    0.04
    + 0.10 * (df["OverTime"] == "Yes")
    + 0.05 * (df["BusinessTravel"] == "Travel_Frequently")
    + 0.04 * (df["YearsAtCompany"] <= 2)
    + 0.03 * (df["JobSatisfaction"] == 1)
)
df["Attrition"] = np.where(np.random.random(n) < risk, "Yes", "No")

df.to_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv", index=False)
print("Created WA_Fn-UseC_-HR-Employee-Attrition.csv")
