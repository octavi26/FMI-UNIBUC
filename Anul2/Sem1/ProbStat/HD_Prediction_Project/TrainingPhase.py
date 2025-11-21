## requires: "pip install pandas"
import pandas as pd
import json

from train import Train
from verify import Verify

file_path = "DataSet/heart.csv"
df = pd.read_csv(file_path)

def CalculateAccuracy(data, procentage):
    ct = 0
    for i in range(len(df)):
        pacientInformation = (df["Age"][i], df["Sex"][i], df["RestingBP"][i], df["Cholesterol"][i], df["FastingBS"][i],
                              df["RestingECG"][i], df["MaxHR"][i], df["ExerciseAngina"][i], df["Oldpeak"][i],
                              df["ST_Slope"][i])
        sick = Verify(data[0], data[1], data[2], pacientInformation) > procentage
        ct += (sick == df["HeartDisease"][i])

    return ct / len(df)

if __name__ == "__main__":
    ageSet = list(set(df["Age"]))
    restingBPSet = list(set(df["RestingBP"]))
    cholesterolSet = list(set(df["Cholesterol"]))
    maxHRSet = list(set(df["MaxHR"]))
    oldpeakSet = list(set(df["Oldpeak"]))

    Thresholds = [20, 110, 170, 150, 1] # 84.3% ACCURACY
    Thresholds = [65, 80, 164, 202, 3] # 84.8% ACCURACY
    Thresholds = [59, 80, 142, 202, 3] # 85.4% ACCURACY
    # Thresholds = [58, 80, 123, 202, 3] # 85.5% ACCURACY -> Best

    bestAge = 0
    mxAccuracy = 0
    for age in ageSet:
        Thresholds[0] = age
        data = Train(df, tuple(Thresholds))
        acc = CalculateAccuracy(data, 0.5)
        if mxAccuracy < acc:
            mxAccuracy = acc
            bestAge = age
    Thresholds[0] = bestAge
    print(mxAccuracy, bestAge)

    bestRestingBP = 0
    mxAccuracy = 0
    for restingBP in restingBPSet:
        Thresholds[1] = restingBP
        data = Train(df, tuple(Thresholds))
        acc = CalculateAccuracy(data, 0.5)
        if mxAccuracy < acc:
            mxAccuracy = acc
            bestRestingBP = restingBP
    Thresholds[1] = bestRestingBP
    print(mxAccuracy, bestRestingBP)

    bestCholesterol = 0
    mxAccuracy = 0
    for cholesterol in cholesterolSet:
        Thresholds[2] = cholesterol
        data = Train(df, tuple(Thresholds))
        acc = CalculateAccuracy(data, 0.5)
        if mxAccuracy < acc:
            mxAccuracy = acc
            bestCholesterol = cholesterol
    Thresholds[2] = bestCholesterol
    print(mxAccuracy, bestCholesterol)

    bestMaxHR = 0
    mxAccuracy = 0
    for maxHR in maxHRSet:
        Thresholds[3] = maxHR
        data = Train(df, tuple(Thresholds))
        acc = CalculateAccuracy(data, 0.5)
        if mxAccuracy < acc:
            maxAccuracy = acc
            bestMaxHR = maxHR
    Thresholds[3] = bestMaxHR
    print(maxAccuracy, bestMaxHR)

    bestOldpeak = 0
    Thresholds[4] = bestOldpeak
    for oldpeak in oldpeakSet:
        oldpeak = int(oldpeak)
        Thresholds[4] = oldpeak
        data = Train(df, tuple(Thresholds))
        acc = CalculateAccuracy(data, 0.5)
        if mxAccuracy < acc:
            bestOldpeak = oldpeak
            mxAccuracy = acc
    Thresholds[4] = bestOldpeak
    print(mxAccuracy, bestOldpeak)

    mxAccuracy = 0
    for p in range(101):
        data = Train(df, tuple(Thresholds))
        mxAccuracy = max(mxAccuracy, CalculateAccuracy(data, p / 100))
    print(mxAccuracy)

    json_data = json.dumps(data)
    with open("data.json", "w") as file:
        json.dump(data, file)