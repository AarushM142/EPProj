import numpy as np
from scipy.special import genlaguerre, factorial, lpmv
import math

class QuantumEngine:
    def __init__(self, a0=1.0):
        self.a0 = a0

    def radial_function(self, n, l, r):
        """Radial part of the wavefunction R_nl(r)"""
        rho = 2.0 * r / (n * self.a0)
        
        # Normalization constant
        prefactor = np.sqrt(
            (2.0 / (n * self.a0))**3 * 
            factorial(n - l - 1) / (2.0 * n * factorial(n + l))
        )
        
        # Generalized Laguerre polynomial L_{n-l-1}^{2l+1} (rho)
        L = genlaguerre(n - l - 1, 2 * l + 1)(rho)
        
        return prefactor * np.exp(-rho / 2.0) * (rho**l) * L

    def real_spherical_harmonic(self, l, m, theta, phi):
        """Real Spherical Harmonic Y_lm(theta, phi)"""
        # Associated Legendre Polynomial P_l^|m| (cos(theta))
        # scipy.special.lpmv(m, l, x) returns P_l^m(x)
        P = lpmv(abs(m), l, np.cos(theta))
        
        # Normalization constant for Y_lm
        norm = np.sqrt(
            ((2 * l + 1) / (4 * np.pi)) * 
            (factorial(l - abs(m)) / factorial(l + abs(m)))
        )
        
        if m > 0:
            return math.sqrt(2) * norm * P * np.cos(m * phi)
        elif m < 0:
            return math.sqrt(2) * norm * P * np.sin(abs(m) * phi)
        else:
            return norm * P

    def get_psi_sq(self, n, l, m, r, theta, phi):
        """Probability density |psi|^2"""
        psi = self.radial_function(n, l, r) * self.real_spherical_harmonic(l, m, theta, phi)
        return psi**2

    def generate_point_cloud(self, n, l, m, num_points=20000):
        """
        Generate 3D points using Monte Carlo sampling.
        We'll use rejection sampling with a volume element correction.
        """
        # Radial extent depends on n
        r_max = (n**2 + 5 * n) * self.a0
        
        # Batch size for sampling iterations
        batch_size = num_points * 10
        
        points_x = []
        points_y = []
        points_z = []
        intensities = []
        total_sampled = 0
        
        while len(points_x) < num_points:
            # Randomly sample r, theta, phi
            total_sampled += batch_size
            # Uniform in volume: r^2 sin(theta)
            r = np.random.uniform(0, r_max, batch_size)
            theta = np.arccos(np.random.uniform(-1, 1, batch_size)) # Uniform in cos(theta)
            phi = np.random.uniform(0, 2 * np.pi, batch_size)
            
            # Compute |psi|^2
            prob = self.get_psi_sq(n, l, m, r, theta, phi)
            
            # Rejection sampling threshold
            # Since |psi|^2 can be very small, we might need a dynamic max
            # For H-atom, max is at r=0 or near it.
            # We'll normalize by a representative max value.
            p_max = np.max(prob) if len(prob) > 0 else 1.0
            if p_max == 0: p_max = 1.0
            
            accept = np.random.uniform(0, p_max, batch_size) < prob
            
            # Filter accepted points
            r_acc = r[accept]
            theta_acc = theta[accept]
            phi_acc = phi[accept]
            prob_acc = prob[accept]
            
            # Convert to Cartesian
            x = r_acc * np.sin(theta_acc) * np.cos(phi_acc)
            y = r_acc * np.sin(theta_acc) * np.sin(phi_acc)
            z = r_acc * np.cos(theta_acc)
            
            points_x.extend(x)
            points_y.extend(y)
            points_z.extend(z)
            intensities.extend(prob_acc)
            
            if len(points_x) > num_points:
                break
        
        # Trim to exact size
        px = np.array(points_x[:num_points])
        py = np.array(points_y[:num_points])
        pz = np.array(points_z[:num_points])
        int_arr = np.array(intensities[:num_points])
        
        return px, py, pz, int_arr, total_sampled

    def get_radial_data(self, n, l, samples=200):
        """
        Calculates 1D radial probability distribution data.
        Returns r, radial wavefunction R(r), and radial probability r^2|R(r)|^2.
        """
        r_max = (n**2 + 5 * n) * self.a0
        r_vals = np.linspace(0, r_max, samples)
        
        R_vals = self.radial_function(n, l, r_vals)
        prob_density = r_vals**2 * (R_vals**2)
        
        # Normalize probability for visualization
        if np.max(prob_density) > 0:
            prob_density = prob_density / np.max(prob_density)
            
        return r_vals, R_vals, prob_density
