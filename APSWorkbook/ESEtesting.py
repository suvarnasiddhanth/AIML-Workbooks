import numpy as np
rng = np.random.default_rng(seed=777)
def flip_a_coin(n):
    return rng.choice(['H', 'T'], size = n)
S=flip_a_coin(10)
print(S[S == 'H'].size/S.size)