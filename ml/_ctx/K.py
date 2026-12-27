import os
os.environ['KERAS_BACKEND'] = 'torch'
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from ml_data import concrete_data, liquefaction_data

# regression: concrete strength
df = concrete_data()
num = ['cement', 'water', 'fly_ash', 'aggregate', 'age']
X, y = df[num], df['strength']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=0)

# classification: soil liquefaction
soil = liquefaction_data()
Xc, yc = soil.drop(columns='liquefied'), soil['liquefied']
Xc_train, Xc_test, yc_train, yc_test = train_test_split(
    Xc, yc, test_size=0.2, stratify=yc, random_state=0)

import keras
from keras import layers
keras.utils.set_random_seed(0)
