import numpy as np
import matplotlib.pyplot as plt

x, y = np.loadtxt("errors.txt", unpack = True)

plt.plot(x, y, 'o--')
plt.show()