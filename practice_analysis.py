import pandas as pd
import sqlite3

# 1. Maan lo ye hamara real-life data hai (Standard Insurance Dataset)
data = {
    'age': [19, 18, 28, 33, 32, 31, 46, 37, 37, 60],
    'sex': ['female', 'male', 'male', 'male', 'male', 'female', 'female', 'female', 'male', 'female'],
    'bmi': [27.9, 33.8, 33.0, 22.7, 28.9, 25.7, 33.4, 27.7, 29.8, 25.8],
    'children': [0, 1, 3, 0, 0, 0, 1, 3, 2, 0],
    'smoker': ['yes', 'no', 'no', 'no', 'no', 'no', 'no', 'no', 'no', 'no'],
    'region': ['southwest', 'southeast', 'southeast', 'northwest', 'northwest', 'southeast', 'southeast', 'northwest', 'northeast', 'northwest'],
    'charges': [16884.92, 1725.55, 4449.46, 21984.47, 3866.86, 3756.62, 8240.59, 7281.51, 6406.45, 28923.14]
}

real_df = pd.DataFrame(data)

# 2. SQL Database se connect karo
conn = sqlite3.connect('real_insurance.db')

# 3. Pandas se seedha SQL Table banao (Ek jhatke mein!)
real_df.to_sql('Insurance_Data', conn, if_exists='replace', index=False)

print("✅ Bhai, Real-Life Insurance Data SQL mein load ho gaya!")

query1 = """
SELECT * FROM Insurance_Data 
WHERE smoker = 'yes' AND bmi > 30
"""
print(pd.read_sql_query(query1, conn))
# Query badal kar check karo
query_test = "SELECT * FROM Insurance_Data WHERE bmi > 30"
result_df = pd.read_sql_query(query_test, conn)

print("--- 30 se zyada BMI wale patients ---")
print(result_df)

# 1. Asali CSV load karo
asali_df = pd.read_csv('insurance.csv') # File ka naam wahi rakho jo download ki hai

deep_dive_query = """
SELECT 
    smoker, 
    CASE 
        WHEN bmi < 25 THEN 'Normal' 
        WHEN bmi BETWEEN 25 AND 30 THEN 'Overweight' 
        ELSE 'Obese (Fat)' 
    END as BMI_Category,
    AVG(charges) as Avg_Bill,
    COUNT(*) as Total_Patients
FROM Asali_Insurance
GROUP BY smoker, BMI_Category
ORDER BY Avg_Bill DESC
"""

report_df = pd.read_sql_query(deep_dive_query, conn)
print("--- Professional Underwriting Report ---")
print(report_df)
import seaborn as sns
import matplotlib.pyplot as plt

plt.figure(figsize=(10,6))
sns.barplot(data=report_df, x='BMI_Category', y='Avg_Bill', hue='smoker')
plt.title('Impact of Smoking and BMI on Medical Charges')
plt.show()

def classify_risk(row):
    # Pharmacy Logic: Age + BMI + Smoking = Risk Score
    score = 0
    
    # 1. Age Factor
    if row['age'] > 50: score += 2
    elif row['age'] > 30: score += 1
    
    # 2. BMI Factor (Standard Medical Ranges)
    if row['bmi'] > 30: score += 3 # Obese
    elif row['bmi'] > 25: score += 1 # Overweight
    
    # 3. Smoking Factor (The Multiplier)
    if row['smoker'] == 'yes': score *= 2
    
    return score

# Naya column banate hain: 'Risk_Score'
asali_df['Health_Risk_Score'] = asali_df.apply(classify_risk, axis=1)

print("--- Naya Domain-Based Data ---")
print(asali_df[['age', 'bmi', 'smoker', 'Health_Risk_Score']].head())
import seaborn as sns
import matplotlib.pyplot as plt

# Sirf numbers wale columns ka correlation nikalna
# 1.0 matlab bahut gehra rishta, 0.0 matlab koi rishta nahi
corr = asali_df.select_dtypes(include=['number']).corr()

plt.figure(figsize=(10, 8))
sns.heatmap(corr, annot=True, cmap='coolwarm', fmt=".2f")
plt.title('Kaunsa Factor Bill ko sabse zyada affect karta hai?')
plt.show()