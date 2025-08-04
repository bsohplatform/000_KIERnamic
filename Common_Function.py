

# Gaussian-Legendre 3 points quadrature
@staticmethod
def gauss_legendre_3pt(f):
    values = [f(x) for x in [-0.77458668, 0, 0.77458668]]
    return 5/9*values[0]+8/9*values[1]+5/9*values[2]

f = lambda x: x**2
print(gauss_legendre_3pt(f))
