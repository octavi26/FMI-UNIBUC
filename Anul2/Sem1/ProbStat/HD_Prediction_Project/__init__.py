import json
from verify import Verify

def printProcentage(p):
    print(str(int(p * 10000) / 100) + "%")

if __name__ == '__main__':
    with open("data.json", "r") as file:
        data = json.load(file)

    while True:
        age = int(input("Age: "))
        sex = input("Sex [M/F]: ")[0].upper()
        restingBP = int(input("Resting BP (resting blood pressure [mm Hg]): "))
        cholesterol = int(input("Cholesterol (serum cholesterol [mm/dl]): "))
        fastingBS = int(input("Fasting BS (fasting blood sugar [1: if Fasting BS > 120 mg/dl, 0: otherwise]): "))
        restingECG = input("Resting ECG (resting electrocardiogram results [Normal/ST/LVH]): ").upper()
        maxHR = int(input("Max HR (maximum heart rate achieved [Numeric value between 60 and 202]): "))
        exerciseAngina = input("Exercise Angina (exercise-induced angina [Y: Yes, N: No]): ")[0].upper()
        oldpeak = float(input("old peak (= ST [Numeric value measured in depression]): "))
        st_slope = input("ST _Slope (the slope of the peak exercise ST segment [Up: upsloping, Flat: flat, Down: down sloping]): ")
        pacientInfo = (age, sex, restingBP, cholesterol, fastingBS, restingECG, maxHR, exerciseAngina, oldpeak, st_slope)
        printProcentage(Verify(data[0], data[1], data[2], pacientInfo))
        break
