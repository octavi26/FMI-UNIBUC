import numpy as np

def solPractica(spamP, sensibilitate, specificitate):
    ctLoterie = 0
    ctSpam = 0
    for i in range(sampleSize):
        p = np.random.random()

        spam = False
        if p < spamP:
            spam = True

        if spam:
            p = np.random.random()
            if p < sensibilitate:
                ctLoterie += 1
                ctSpam += 1
        else:
            p = np.random.random()
            if p > specificitate:
                ctLoterie += 1

    prob = int(ctSpam / ctLoterie * 10000) / 100
    print(str(prob) + "%")

if __name__ == '__main__':
    sampleSize = 100000
    spamP = 0.3
    sensibilitate = 0.8
    specificitate = 1 - 0.05
    solPractica(spamP, sensibilitate, specificitate)