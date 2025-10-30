import numpy as np
import matplotlib.pyplot as plt
plt.style.use('dark_background')
ax = plt.gca()
# ax.set_aspect('equal', 'box')
# ax.set_xlim((-1,1))

if __name__ == "__main__":
    sampleSize = 100000

    lastPoint = [0, 0]
    for p in range(20, 2, -1):
        E = 0

        for i in range(sampleSize):
            fixedPrice = 10
            prob = 1/p
            iterationCount = 0
            sum = 100
            desired_sum = 1000

            while(sum <= desired_sum):
                sum -= fixedPrice
                prize = 1
                while np.random.random() > prob:
                    prize *= 2
                sum += prize
                iterationCount += 1

            E += iterationCount

        print(E / sampleSize)
        newPoint = [1/p, E / sampleSize]
        plt.plot([lastPoint[0], newPoint[0]], [lastPoint[1], newPoint[1]], linewidth=2, color='r')
        lastPoint = newPoint

    plt.show()