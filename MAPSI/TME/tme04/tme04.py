import numpy as np
import matplotlib.pyplot as plt
import pickle as pkl

def normale_bidim(x, mu, sig):
    N = len(x)
    denom = ((2 * np.pi)**(N/2)) * np.linalg.det(sig)**(1/2)
    exp_pow = (-1/2)*(
        (x-mu)
        @ np.linalg.inv(sig) 
        @ ((x-mu).transpose()))
    return (1/denom) * np.exp(exp_pow)

def estimation_nuage_haut_gauche():
    mu = [4.25, 80.]
    #covariance
    sig = [
        # Pour l'axe 1 càd X (sig[0]) la plupart des points sont entre 4 et 5, donc l'écart type = (5-4)/2 = 0.5 et la variance est 0.25
        [0.25, 0.],
        # Pour l'axe 2 càd Y (sig[1]) la plupart des points sont entre 73 et 85, donc l'écart type = (87-73)/2 = 14/2 = 7 et la variance est 49
        [0., 49.]]
    # pour la diagonale de covariance on pose 0, 0 car la covariance est positive 
    # et la longuer de l'éruption incremente par rapport à l'intervalle pas énormément (distribution "/" de cercle  n'est pas trop allongée)

    #on peut aussi faire comme ça:
    # Pour la covariance, on sait quelle va etre positive, quand le temps dattente augmente l'éruption est grande et inversement
    # On pose la covaraince égale au produit des équart type diviser par 2 car le nuage est ni trop mince ni trop large
    #sigma[0][1]=0.5 * 6 * 0.5 = (0.25*36) / (2)^2 = 6 / (2)^2 = 6 * (0.5)^2 = 1.5 
    #sigma[1][0]=0.5 * 6 * 0.5
    return mu, sig

def init(x):
    # X est de shape [
    #       0(x), 1(y)     -----(nb des axes)
    #       [    ,    ], 0
    #       [    ,    ],
    #       ...
    #       [    ,    ] 271 ----(nb de points)
    # ]
    pi = np.array([0.5, 0.5] ) 
    mu =  np.array([
            #    [np.mean(x[:, 0])+1,np.mean(x[:, 1]+1)],
            np.mean(x, axis= 0) + 1, # axis = 0 <=> sur les lignes, ajouter 1 pour mu1
            #    [np.mean(x[:, 0]-1), np.mean(x[:, 1])-1]
            np.mean(x, axis= 0) - 1  # axis = 0 <=> sur les lignes, retrancher 1 pour mu1
            ])
    # np.cov de NumPy a une règle spéciale : 
    # elle s'attend à ce que les lignes représentent les variables 
    # et les colonnes représentent les les points
    # => on transpose
    sig = np.array([np.cov(x.T),np.cov(x.T)])
    return  pi, mu, sig

def Q_i_logic(x, pi, mu, sig):
    q = np.empty((len(pi), len(x)))
    for i, xi in enumerate(x):

            #Qi(Y0)
        q[0, i] =(pi[0]*normale_bidim(xi, mu[0], sig[0])/
            (pi[0]*normale_bidim(xi, mu[0], sig[0]) + pi[1]*normale_bidim(xi, mu[1], sig[1])))

            #Qi(Y1)
        q[1, i]  =(pi[1]*normale_bidim(xi, mu[1], sig[1])/
            (pi[0]*normale_bidim(xi, mu[0], sig[0]) + pi[1]*normale_bidim(xi, mu[1], sig[1])))
    return q

#À CHANGER:
# pour chaque pi calcuer et non pas pour pi de len 2

def Q_i(x, pi, mu, sig):
    q = np.empty((len(pi), len(x)))
    for i, xi in enumerate(x):
        denom = np.sum([pi[i]*normale_bidim(xi, mu[i], sig[i]) for i, _ in enumerate(pi)])
        for p_indice, _ in enumerate(pi):
            #Qi(Y0), Qi(Y1)
            q[p_indice, i] =pi[p_indice]*normale_bidim(xi, mu[p_indice], sig[p_indice])/denom
    return q

def update_param(X, q, pi, mu, Sig):
    mu_u = mu.copy()
    Sig_u = Sig.copy()
    pi_u = pi.copy()
    for i, _ in enumerate(mu):
        mu_u[i] = np.dot( q[i], X ) / np.sum( q[i]) # np.sum([ q[i][xi]*X[xi]  / ...

    for i, _ in enumerate(Sig):
        diff = X - mu_u[i]
        Sig_u[i] = (diff.T * q[i]) @ diff / np.sum(q[i])
        # Sig_u[i] = (q[i][:, None] * diff).T @ diff / np.sum(q[i]) #CORRECTION
        # Sig_u[i] = np.sum((q[i] * (X - mu_u[i]).transpose()) @ (X - mu_u[i])) / np.sum(q[i]) #MA VERSION QUI MARCHE PAS

    denom = np.sum(q)
    for i, _ in enumerate (pi):
        pi_u[i] = np.sum(q[i]) / denom
    return pi_u, mu_u, Sig_u

#MA VERSION DU Début un peu moche
# def update_param(X, q, pi, mu, Sig):
#     mu_u = mu.copy()
#     Sig_u = Sig.copy()
#     pi_u = pi.copy()
#     for mu_i, _ in enumerate(mu):
#         mu_u[mu_i] = np.sum([ 
#                     q[mu_i][i]*X[i] for i in range(len(X))
#                 ]) / np.sum([
#                     q[mu_i][i] for i in range(len(X))
#                 ])

def EM(X, initFunc=init, nIterMax=100, saveParam=None):
    import os # ajout de bibliothèque utile avant la méthode
    k = 0
    pi, mu, sig = init(X)
    q = Q_i(X, pi, mu, sig)
    pi_u, mu_u, sig_u = update_param(X, q, pi,mu, sig)
    while not np.allclose(mu_u, mu, rtol=1e-5, atol=1e-8) and k<nIterMax: #allcloose CONVERGENCE
        if saveParam is not None:                                         # détection de la sauvergarde
            if not os.path.exists(saveParam[:saveParam.rfind('/')]):     # création du sous-répertoire
                os.makedirs(saveParam[:saveParam.rfind('/')])
                pkl.dump({'pi':pi_u, 'mu':mu_u, 'Sig': sig_u},\
                     open(saveParam+str(k)+".pkl",'wb')) 
        pi, mu, sig = pi_u, mu_u, sig_u
        q = Q_i(X, pi, mu, sig)
        pi_u, mu_u, sig_u = update_param(X, q, pi,mu, sig)
        mu
        k+=1
    return k, pi, mu, sig


def init_4(x):
    pi = np.array([0.25, 0.25, 0.25, 0.25] ) 
    mu =  np.array([
            #    [np.mean(x[:, 0])+1,np.mean(x[:, 1]+1)],
            np.mean(x, axis= 0) + 1, # axis = 0 <=> sur les lignes, ajouter 1 pour mu1
            #    [np.mean(x[:, 0]-1), np.mean(x[:, 1])-1]
            np.mean(x, axis=0) + [-1, 1],
            np.mean(x, axis=0) + [1, -1],
            np.mean(x, axis= 0) - 1  # axis = 0 <=> sur les lignes, retrancher 1 pour mu1
            ])
    sig = np.array([np.cov(x.T),np.cov(x.T), np.cov(x.T),np.cov(x.T)])
    return  pi, mu, sig


def bad_init_4(x):
    pi = np.array([0.25, 0.25, 0.25, 0.25] ) 
    mu =  np.array([
            #    [np.mean(x[:, 0])+1,np.mean(x[:, 1]+1)],
            np.mean(x, axis= 0) + [4,2], # axis = 0 <=> sur les lignes, ajouter 1 pour mu1
            #    [np.mean(x[:, 0]-1), np.mean(x[:, 1])-1]
            np.mean(x, axis=0) + [3, 4],
            np.mean(x, axis=0) + [0, 0],
            np.mean(x, axis= 0) + [-5, 0]  # axis = 0 <=> sur les lignes, retrancher 1 pour mu1
            ])
    sig = np.array([np.cov(x.T),np.cov(x.T), np.cov(x.T),np.cov(x.T)])
    return  pi, mu, sig

# ---------------------------- PARTIE B: EM sur les images des chiffres ------------------

def init_B(Xu):
    pi = [0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1]
    # theta = np.array([np.mean(
    #     # Xu[:10][:], 
    #     Xu[3*c:3*c + 3],
    #     axis = 0) for c in range(10)])
    theta = np.array([
        (Xu[3*c : 3*c + 3].sum(axis=0) + 1) / 4.2 #lissage laplacien pour etre entre 0 et 1
        for c in range(10)
    ])
    return pi, theta
#ON A TROUVÉ:
    # - des moyennes pour chaque classe pi(0...9) 
    # qu'on conserve dans theta 
    # [
    #...
    # [0(moyenne pour pixel 0)..256] (classe 0)
    # []
    #....
    # [] (classe 9)
    # ]

def logpobsBernoulli(Xu,theta):
    eps = 1e-10
    theta = np.clip(theta, eps, 1 - eps)
    # return np.sum([Xu[i]*np.log(theta[i]) + (1-Xu[i])*np.log(1-theta[i]) for i in range(256)])
    return np.sum(Xu*np.log(theta) + (1-Xu)*np.log(1-theta))
#ON A TROUVÉ
# pour l'image Xu_i 
#       - (par exemple l'image de chiffre 0)
# la vraisemblance pour la classe theta_i 
#       - (par exemple à quel point l'image 0 correspond à la classe 7)

def Q_i_B(Xu, pi, theta):
    # Pour chaque observation x, on calcul P(pi|x,theta)=P[x|pi,theta]*pi/P(X)
    #=>P(pi|x,theta) =P[x|pi,theta]*pi/Sum(P(X|pi,theta)*pi
    q = np.empty((len(pi), len(Xu)))
    for i, xi in enumerate(Xu):
        nom = np.array([logpobsBernoulli(xi, theta[c]) + np.log(pi[c])  for c, _ in enumerate(pi)])
        s = np.max(nom)
        denom = s + np.log(np.sum(np.exp(nom - s)))
        proba = np.exp(nom - denom)
        q[np.argmax(proba), i] = 1
    return q
#ON A TROUVÉ
# une proba (X_i * pi_i) / X * pi
# avec X_i = log vraisemblance pour la classe pi_i avec proba pi_i (0.1)
# q = 
# [
# classe q0 = [image0 .... image6229] (la vraisemblance de chaque image par rapport à clase 0) / (la vraisemblace totale)
# classe q1 = [image0 .... image6229]
# ....
# classe q10 =[image0 .... image6229]
# ]

# def update_param_B(Xu, q, pi, theta):
#     theta_u = theta.copy()
#     pi_u = pi.copy()
#     for i, _ in enumerate(theta):
#         if np.sum(q[i]) > 0:
#             theta_u[i] = np.sum(q[i][:, None] * Xu, axis=0) / np.sum(q[i])
#     denom = np.sum(q)
#     for i, _ in enumerate (pi):
#         if np.sum(q[i]) > 0:
#             pi_u[i] = np.sum(q[i]) / denom
#     return pi_u, theta_u

def update_param_B(Xu, q, pi, theta):
    theta_u = theta.copy()
    pi_u = pi.copy()
    for i, _ in enumerate(theta):
        if  np.sum(q[i]) >0:
            theta_u[i] = np.sum(q[i][:, None] * Xu, axis=0) / np.sum(q[i])
        # else:
        #     theta_u[i] = Xu[np.random.randint(len(Xu))]
    # denom = np.sum(q)
    # denom = len(Xu)
    # for i, _ in enumerate (pi):
    #     # denom = np.sum(q)
    #     # if denom>0:
    #     # pi_u[i] = np.sum(q[i]) / denom
    #     pi_u[i] = np.sum(q[i][:, None] * Xu, axis=0) / denom

    denom = len(Xu)

    for i, _ in enumerate(pi):
        pi_u[i] = np.sum(q[i]) / denom


    return pi_u, theta_u


def EM_B(Xu,initFunc=init_B,nIterMax=100,saveParam=None):
    # import os # ajout de bibliothèque utile avant la méthode
    k = 0
    pi, theta = initFunc(Xu)
    q = Q_i_B(Xu, pi, theta)
    pi_u, theta_u = update_param_B(Xu, q, pi, theta)
    while np.abs(theta_u - theta).max() >= 1e-3 and k<nIterMax: #allcloose CONVERGENCE
        # if saveParam is not None:                                         # détection de la sauvergarde
        #     if not os.path.exists(saveParam[:saveParam.rfind('/')]):     # création du sous-répertoire
        #         os.makedirs(saveParam[:saveParam.rfind('/')])
        #         pkl.dump({'pi':pi_u, 'mu':theta_u},\
        #              open(saveParam+str(k)+".pkl",'wb')) 
        pi, theta = pi_u, theta_u
        q = Q_i_B(Xu, pi, theta)
        pi_u, theta_u = update_param_B(Xu, q, pi,theta)
        k+=1
    return k, pi, theta


#------------------------------------------------------------------------------------------------------------

#La pureté :

#pureté(c) = taux d'image dans le cluster qui représente le "chiffre" le plus représenter dans le cluster
# Exemple : cluster de 100 images, 80 sont des « 7 », 15 des « 9 », 5 des « 4 » → majoritaire = 7, pureté = 80/100 = 0,8.
# Ca permet de dire si oui on nous l'algo a bien fonctionner et chaque cluster contient bien presque que les meme éléments

def calcul_purete(Xu, Yu, pi, theta):
    q = Q_i_B(Xu, pi, theta)
    Y_hat = q.argmax(axis=0)
    K = len(pi)
    purete = np.zeros(K)
    poids = np.zeros(K)
    for c in range(K):
        Y_hat_c = Yu[Y_hat == c]                       # vrais chiffres du cluster c
        poids[c] = len(Y_hat_c)                        # taille du cluster
        if len(Y_hat_c) > 0:
            val, count = np.unique(Y_hat_c, return_counts=True)
            purete[c] = count.max() / len(Y_hat_c)     # part de la classe majoritaire
    return purete, poids