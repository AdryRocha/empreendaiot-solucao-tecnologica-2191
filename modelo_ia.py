# Treinamento batch reproduzível com temperaturas sintéticas.
from sklearn.ensemble import IsolationForest
import numpy as np

def treinar():
    dados = np.random.default_rng(2191).normal(23, 2, (1000, 1))
    return IsolationForest(random_state=2191, contamination=0.03).fit(dados)

# Modelo treinado uma vez por processo, sem depender de serviços externos.
modelo = treinar()

def anomalia(temperatura):
    return int(modelo.predict([[temperatura]])[0] == -1)
