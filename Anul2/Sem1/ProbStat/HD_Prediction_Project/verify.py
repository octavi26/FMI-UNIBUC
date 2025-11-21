import json

def Verify(H, Tresh, Probability, Inputs):
    ## P(H|E1,E2,...,En) = P(H) * PI( P(Ei|H) ) / P(E1,E2,...,En)

    age, sex, restingBP, cholesterol, fastingBS, restingECG, maxHR, exerciseAngina, oldpeak, st_slope = Inputs

    E1 = int(age > Tresh[0])
    E2 = sex == Tresh[1]
    E3 = restingBP > Tresh[2]
    E4 = cholesterol > Tresh[3]
    E5 = fastingBS == Tresh[4]
    E6 = restingECG == Tresh[5]
    E7 = maxHR > Tresh[6]
    E8 = exerciseAngina == Tresh[7]
    E9 = oldpeak == Tresh[8]
    E10 = st_slope == Tresh[9]

    P_E1_H  = (1 - E1) + (2 * E1 + -1)   * Probability["sensibility"]["Age"]
    P_E2_H  = (1 - E2) + (2 * E2 + -1)   * Probability["sensibility"]["Sex"]
    P_E3_H  = (1 - E3) + (2 * E3 + -1)   * Probability["sensibility"]["RestingBP"]
    P_E4_H  = (1 - E4) + (2 * E4 + -1)   * Probability["sensibility"]["Cholesterol"]
    P_E5_H  = (1 - E5) + (2 * E5 + -1)   * Probability["sensibility"]["FastingBS"]
    P_E6_H  = (1 - E6) + (2 * E6 + -1)   * Probability["sensibility"]["RestingECG"]
    P_E7_H  = (1 - E7) + (2 * E7 + -1)   * Probability["sensibility"]["MaxHR"]
    P_E8_H  = (1 - E8) + (2 * E8 + -1)   * Probability["sensibility"]["ExerciseAngina"]
    P_E9_H  = (1 - E9) + (2 * E9 + -1)   * Probability["sensibility"]["Oldpeak"]
    P_E10_H = (1 - E10) + (2 * E10 + -1) * Probability["sensibility"]["ST_Slope"]

    P_E1_nH  = (1 - E1) + (2 * E1 + -1)   * Probability["specificity"]["Age"]
    P_E2_nH  = (1 - E2) + (2 * E2 + -1)   * Probability["specificity"]["Sex"]
    P_E3_nH  = (1 - E3) + (2 * E3 + -1)   * Probability["specificity"]["RestingBP"]
    P_E4_nH  = (1 - E4) + (2 * E4 + -1)   * Probability["specificity"]["Cholesterol"]
    P_E5_nH  = (1 - E5) + (2 * E5 + -1)   * Probability["specificity"]["FastingBS"]
    P_E6_nH  = (1 - E6) + (2 * E6 + -1)   * Probability["specificity"]["RestingECG"]
    P_E7_nH  = (1 - E7) + (2 * E7 + -1)   * Probability["specificity"]["MaxHR"]
    P_E8_nH  = (1 - E8) + (2 * E8 + -1)   * Probability["specificity"]["ExerciseAngina"]
    P_E9_nH  = (1 - E9) + (2 * E9 + -1)   * Probability["specificity"]["Oldpeak"]
    P_E10_nH = (1 - E10) + (2 * E10 + -1) * Probability["specificity"]["ST_Slope"]

    ## P(E1,E2,...,En) = P(H) * PI( P(Ei|H) ) + P(~H) * PI( P(Ei|~H) )

    numerator = H * P_E1_H * P_E2_H * P_E3_H * P_E4_H * P_E5_H * P_E6_H * P_E7_H * P_E8_H * P_E9_H * P_E10_H
    denominator = numerator + (1-H) * P_E1_nH * P_E2_nH * P_E3_nH * P_E4_nH * P_E5_nH * P_E6_nH * P_E7_nH * P_E8_nH * P_E9_nH * P_E10_nH

    return numerator / denominator

if __name__ == '__main__':
    with open("data.json", "r") as file:
        data = json.load(file)

    print(Verify(data[0], data[1], data[2], (38, "M", 110, 196, 0, "Normal", 166, "N", 0, "Flat")))
