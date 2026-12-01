import matplotlib.pyplot as plt
from sklearn.svm import SVC

import numpy as np
from skimage.util import view_as_windows, view_as_blocks


def ex1(imagine, d=3):
    pad_width = d // 2
    imagine_padded = np.pad(imagine, pad_width, mode='edge')

    ferestre = view_as_windows(imagine_padded, (d, d))
    pixeli_centrali = view_as_windows(imagine_padded, (d, d))[:, :, d // 2, d // 2]

    matrice_binare = ferestre >= pixeli_centrali[:, :, np.newaxis, np.newaxis]
    ponderi = 2 ** np.arange(d * d).reshape((d, d))
    valori_zecimale = (matrice_binare * ponderi).sum(axis=(2, 3)).astype(int)

    num_bins = 2 ** (d * d)
    histograma, _ = np.histogram(valori_zecimale, bins=num_bins, range=(0, num_bins))
    histograma = histograma.astype(float)
    histograma /= histograma.sum()

    return histograma

def ex2(image, k=10):
    h, w = image.shape
    img_crop = image[:h - (h % 3), :w - (w % 3)]

    Gy, Gx = np.gradient(img_crop)
    G = np.sqrt(Gx ** 2 + Gy ** 2)

    blocuri_G = view_as_blocks(G, block_shape=(3, 3))
    blocuri_img = view_as_blocks(img_crop, block_shape=(3, 3))

    mean_G = blocuri_G.mean(axis=(2, 3))

    idx = np.argsort(mean_G.ravel())[::-1][:k]
    return blocuri_img[np.unravel_index(idx, mean_G.shape)].ravel()

def ex3(image):
    Gy, Gx = np.gradient(image)
    G = np.sqrt(Gx**2 + Gy**2)
    theta = np.arctan2(Gy, Gx) * 180.0 / np.pi
    theta[theta < 0] += 180

    Z = np.zeros_like(G)
    G_pad = np.pad(G, 1, mode='constant')

    E = G_pad[1:-1, 2:]
    W = G_pad[1:-1, :-2]
    N = G_pad[:-2, 1:-1]
    S = G_pad[2:, 1:-1]
    NE = G_pad[:-2, 2:]
    SW = G_pad[2:, :-2]
    NW = G_pad[:-2, :-2]
    SE = G_pad[2:, 2:]

    mask_0 = ((0 <= theta) & (theta < 22.5)) | ((157.5 <= theta) & (theta <= 180))
    mask_45 = (22.5 <= theta) & (theta < 67.5)
    mask_90 = (67.5 <= theta) & (theta < 112.5)
    mask_135 = (112.5 <= theta) & (theta < 157.5)

    Z[mask_0] = np.where((G[mask_0] > E[mask_0]) & (G[mask_0] > W[mask_0]), G[mask_0], 0)
    Z[mask_45] = np.where((G[mask_45] > NE[mask_45]) & (G[mask_45] > SW[mask_45]), G[mask_45], 0)
    Z[mask_90] = np.where((G[mask_90] > N[mask_90]) & (G[mask_90] > S[mask_90]), G[mask_90], 0)
    Z[mask_135] = np.where((G[mask_135] > NW[mask_135]) & (G[mask_135] > SE[mask_135]), G[mask_135], 0)

    return Z.ravel()

def ex4(imagine, block_size = 4, d = 3):
    h, w = imagine.shape
    # Decupăm imaginea pentru a se împărți perfect în regiuni de dimensiune block_size
    img_crop = imagine[:h - (h % block_size), :w - (w % block_size)]

    # Împărțim imaginea în regiuni distincte (care nu se suprapun)
    regiuni = view_as_blocks(img_crop, block_shape=(block_size, block_size))
    vectori_regiuni = []

    # Parcurgem fiecare regiune distinctă
    for i in range(regiuni.shape[0]):
        for j in range(regiuni.shape[1]):
            regiune = regiuni[i, j]
            pad_width = d // 2
            regiune_padded = np.pad(regiune, pad_width, mode='edge')
            ferestre = view_as_windows(regiune_padded, (d, d))
            pixeli_centrali = ferestre[:, :, pad_width, pad_width]
            matrice_binare = ferestre >= pixeli_centrali[:, :, np.newaxis, np.newaxis]
            vectori_regiuni.append(matrice_binare.ravel())

    return np.concatenate(vectori_regiuni)

def data(train_data, train_labels, test_data, test_labels, function):
    X1 = np.array([function(img) for img in train_data])
    y1 = np.array(train_labels)
    X2 = np.array([function(img) for img in test_data])
    y2 = np.array(test_labels)

    return X1, y1, X2, y2

def model_KNN(train_data, train_labels, test_data, test_labels, k=3):
    X_train_bin = np.array([ex4(img) for img in train_data])
    X_test_bin = np.array([ex4(img) for img in test_data])
    predictii = []

    for x_test in X_test_bin:
        distante = np.sum(X_train_bin != x_test, axis=1)
        indici_vecini = np.argsort(distante)[:k]
        etichete_vecini = train_labels[indici_vecini]

        clasa_prezisa = np.bincount(etichete_vecini).argmax()
        predictii.append(clasa_prezisa)

    return np.sum(predictii == test_labels) / len(test_labels)

if __name__ == '__main__':
    train_data = np.loadtxt("data/train_images.txt")
    train_labels = np.loadtxt("data/train_labels.txt").astype(int)
    test_data = np.loadtxt("data/test_images.txt")
    test_labels = np.loadtxt("data/test_labels.txt").astype(int)

    train_data = train_data.reshape(-1, 28, 28)
    test_data = test_data.reshape(-1, 28, 28)
    plt.plot(ex2(train_data[15]))
    # train_data, train_labels, test_data, test_labels = data(train_data, train_labels,
    #                                                         test_data, test_labels, ex2)
    #
    # model = SVC()
    # model.fit(train_data, train_labels)
    # score = model.score(test_data, test_labels)
    # print(score)

    # score = model_KNN(train_data, train_labels, test_data, test_labels)
    # print(score)