import numpy as np

def Calcul(bugP, sensibilitate, specificitate):
    falseIncorrectCases = 0
    totalIncorrectCases = 0

    P = np.random.random(3 * sampleSize)
    for i in range(0, sampleSize, 3):
        p = P[i]
        corect = True
        if p < bugP:
            corect = False

        if corect:
            p = P[i + 1]
            if p < specificitate:
                totalIncorrectCases += 1
        else:
            p = P[i + 2]
            if p > sensibilitate:
                totalIncorrectCases += 1
                falseIncorrectCases += 1

    probPractica = int(falseIncorrectCases / totalIncorrectCases * 10000) / 100
    probTeoretica = int((1 - sensibilitate) * bugP / ((1 - sensibilitate) * bugP + specificitate * (1 - bugP)) * 10000) / 100
    print(str(probTeoretica) + "% VS " + str(probPractica) + "%")


if __name__ == "__main__":
    sampleSize = 30000000
    #Punct a)
    Calcul(0.75, 0.95, 0.98)
    #Punct b)
    Calcul(0.05, 0.95, 0.98)