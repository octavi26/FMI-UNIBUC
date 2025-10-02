import math
import numpy as np
import matplotlib.pyplot as plt
plt.style.use('dark_background')
ax = plt.gca()
ax.set_aspect('equal', 'box')
ax.set_xlim((-1,1))

def draw_circle_and_triangle(ax):
    circle = plt.Circle((0,0), 1, color='w', linewidth=2, fill=False)
    ax.add_patch(circle)

    alpha = np.pi / 2
    beta = 7 * np.pi / 6
    gamma = 11 * np.pi / 6

    plt.plot([np.cos(alpha), np.cos(beta)], [np.sin(alpha), np.sin(beta)], linewidth = 2, color='g')
    plt.plot([np.cos(alpha), np.cos(gamma)], [np.sin(alpha), np.sin(gamma)], linewidth = 2, color='g')
    plt.plot([np.cos(gamma), np.cos(beta)], [np.sin(gamma), np.sin(beta)], linewidth = 2, color='g')

if __name__ == "__main__":
    sampleSize = 100000
    drawSampleSize = 2000
    ct = 0
    varianta = 3

    if varianta == 1:
        for i in range(sampleSize):
            alpha = np.random.random() * 2 * np.pi
            beta = np.random.random() * 2 * np.pi
            x1, y1 = np.cos(alpha), np.sin(alpha)
            x2, y2 = np.cos(beta), np.sin(beta)
            col = 'r'
            if ((x1-x2)*(x1-x2) + (y1-y2)*(y1-y2)) > 3:
                col = 'b'
                ct += 1
            if i < drawSampleSize:
                plt.plot([x1, x2], [y1, y2], linewidth = 2, color = col, alpha=0.1)
        
    if varianta == 2:
        for i in range(sampleSize):
            alpha = np.random.random() * 2 * np.pi
            dist = np.random.random()
            halfAngle =np.arccos(dist)
            x1, y1 = np.cos(alpha - halfAngle), np.sin(alpha - halfAngle)
            x2, y2 = np.cos(alpha + halfAngle), np.sin(alpha + halfAngle)
            col = 'r'
            if ((x1-x2)*(x1-x2) + (y1-y2)*(y1-y2)) > 3:
                col = 'b'
                ct += 1
            if i < drawSampleSize:
                plt.plot([x1, x2], [y1, y2], linewidth = 2, color = col, alpha=0.1)

    if varianta == 3:
        for i in range(sampleSize):
            X = (np.random.random()-0.5) * 2
            Y = (np.random.random()-0.5) * 2
            while X**2 + Y**2 > 1:
                X = (np.random.random()-0.5) * 2
                Y = (np.random.random()-0.5) * 2
            
            alpha = np.arctan2(Y, X)
            dist = np.sqrt(X**2 + Y**2)
            halfAngle =np.arccos(dist)
            x1, y1 = np.cos(alpha - halfAngle), np.sin(alpha - halfAngle)
            x2, y2 = np.cos(alpha + halfAngle), np.sin(alpha + halfAngle)
            col = 'r'
            if np.sqrt(X**2 + Y**2) < 1/2:
                col = 'b'
                ct += 1
            if i < drawSampleSize:
                plt.plot([x1, x2], [y1, y2], linewidth = 2, color = col, alpha=0.1)

    print(ct / sampleSize)
    draw_circle_and_triangle(ax)
    plt.show()