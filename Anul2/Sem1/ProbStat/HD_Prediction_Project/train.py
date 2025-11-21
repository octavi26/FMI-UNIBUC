import pandas as pd

file_path = "DataSet/heart.csv"
df = pd.read_csv(file_path)

def Train(df, Thresholds):
    ageThreshold, restingBPThreshold, cholesterolThreshold, maxHRThreshold, oldpeakThreshold = Thresholds
    diseas = ""
    for property in df:
        diseas = property

    filter_zeros = df[diseas] == 0
    filter_ones = df[diseas] == 1

    df_healthy = df[filter_zeros]
    df_sick = df[filter_ones]

    nrHealthy = len(df_healthy)
    nrSick = len(df_sick)
    sickProbability = nrSick / (nrHealthy + nrSick)

    Probability = {"sensibility" : {}, "specificity" : {}}

    for property in df_sick:
        ct = 0
        for x in df_sick[property]:
            match property:
                case "Age":
                    ct += (x > ageThreshold)
                case "Sex":
                    ct += (x == "M")
                case "RestingBP":
                    ct += (x > restingBPThreshold)
                case "Cholesterol":
                    ct += (x > cholesterolThreshold)
                case "FastingBS":
                    ct += x
                case "RestingECG":
                    ct += (x == "ST")
                case "MaxHR":
                    ct += (x > maxHRThreshold)
                case "ExerciseAngina":
                    ct += (x == "N")
                case "Oldpeak":
                    ct += (x > oldpeakThreshold)
                case "ST_Slope":
                    ct += (x == "Up")
        Probability["sensibility"][property] = ct / nrSick

    for property in df_healthy:
        ct = 0
        for x in df_healthy[property]:
            match property:
                case "Age":
                    ct += (x > ageThreshold)
                case "Sex":
                    ct += (x == "M")
                case "RestingBP":
                    ct += (x > restingBPThreshold)
                case "Cholesterol":
                    ct += (x > cholesterolThreshold)
                case "FastingBS":
                    ct += x
                case "RestingECG":
                    ct += (x == "ST")
                case "MaxHR":
                    ct += (x > maxHRThreshold)
                case "ExerciseAngina":
                    ct += (x == "N")
                case "Oldpeak":
                    ct += (x > oldpeakThreshold)
                case "ST_Slope":
                    ct += (x == "Up")
        Probability["specificity"][property] = ct / nrSick

    data = [sickProbability, [ageThreshold, "M", restingBPThreshold, cholesterolThreshold, 1, "ST", maxHRThreshold, "N",
                              oldpeakThreshold, "Up"], Probability]

    return data

if __name__ == "__main__":
    data = Train(df, (20, 110, 170, 150, 1))

