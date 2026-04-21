import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
from mpl_toolkits.mplot3d import Axes3D
from scipy.special import genlaguerre, legendre
import matplotlib.cm as cm
from matplotlib.colors import Normalize
import math

class AtomicOrbitalVisualizer:
    def __init__(self):
        # Create figure with nice styling
        self.fig = plt.figure(figsize=(22, 13))
        self.fig.patch.set_facecolor('#050a12')
        
        # Add main title
        self.fig.suptitle('⚛ ATOMIC ORBITAL VISUALIZER', 
                         fontsize=22, fontweight='bold', color='#00FFE0', y=0.988)
        self.fig.text(0.5, 0.955, 'Interactive Hydrogen-like Electron Density Model', 
                     fontsize=12, ha='center', color='#66FFFF', style='italic')
        
        # CLEAN LAYOUT:
        # 0.96-1.00: Title area (reserved)
        # 0.36-0.96: Visualization zone (3D plot + info panel)
        # 0.30-0.36: Slider labels zone
        # 0.05-0.30: Sliders zone (3 sliders stacked)
        # Bottom: Reset button + help
        
        # Create main 3D plot on LEFT side
        self.ax3d = self.fig.add_axes([0.05, 0.36, 0.58, 0.60], projection='3d')
        self.ax3d.set_facecolor('#0f1419')
        
        # Add border around 3D plot
        rect_3d = plt.Rectangle((0.045, 0.355), 0.595, 0.605, fill=False, 
                               transform=self.fig.transFigure, edgecolor='#00FFE0', linewidth=2)
        self.fig.patches.append(rect_3d)
        
        # Create info panel on RIGHT side
        self.ax_info = self.fig.add_axes([0.65, 0.36, 0.32, 0.60])
        self.ax_info.axis('off')
        self.ax_info.set_facecolor('#0a0e1a')
        
        # Add border around info panel
        rect_info = plt.Rectangle((0.645, 0.355), 0.33, 0.605, fill=False,
                                 transform=self.fig.transFigure, edgecolor='#00D9FF', linewidth=2)
        self.fig.patches.append(rect_info)
        
        # Quantum number variables
        self.n = 2
        self.l = 0
        self.m = 0
        self.updating = False
        
        # --- SLIDERS ZONE (0.05-0.30) ---
        
        # Add slider labels first (positioned in label zone 0.30-0.36)
        self.fig.text(0.07, 0.330, 'Principal Quantum Number (n)', 
                     fontsize=9, color='#66FFFF', fontweight='bold')
        self.fig.text(0.07, 0.255, 'Azimuthal Quantum Number (l)', 
                     fontsize=9, color='#66FFFF', fontweight='bold')
        self.fig.text(0.07, 0.180, 'Magnetic Quantum Number (m)', 
                     fontsize=9, color='#66FFFF', fontweight='bold')
        
        # Slider for n (y: 0.275-0.305)
        ax_n = self.fig.add_axes([0.07, 0.275, 0.52, 0.032])
        ax_n.set_facecolor('#1a2332')
        for spine in ax_n.spines.values():
            spine.set_color('#45B7D1')
            spine.set_linewidth(0.8)
        self.slider_n = Slider(ax_n, 'n', 1, 5, valinit=2, valstep=1, 
                              color='#FF6B6B', track_color='#2a3d4f')
        
        # Slider for l (y: 0.200-0.230)
        ax_l = self.fig.add_axes([0.07, 0.200, 0.52, 0.032])
        ax_l.set_facecolor('#1a2332')
        for spine in ax_l.spines.values():
            spine.set_color('#45B7D1')
            spine.set_linewidth(0.8)
        self.slider_l = Slider(ax_l, 'l', 0, 4, valinit=0, valstep=1,
                              color='#4ECDC4', track_color='#2a3d4f')
        
        # Slider for m (y: 0.125-0.155)
        ax_m = self.fig.add_axes([0.07, 0.125, 0.52, 0.032])
        ax_m.set_facecolor('#1a2332')
        for spine in ax_m.spines.values():
            spine.set_color('#45B7D1')
            spine.set_linewidth(0.8)
        self.slider_m = Slider(ax_m, 'm', -4, 4, valinit=0, valstep=1,
                              color='#45B7D1', track_color='#2a3d4f')
        
        # Style slider text with better contrast
        for slider in [self.slider_n, self.slider_l, self.slider_m]:
            plt.setp(slider.label, color='#00FFE0', fontsize=11, fontweight='bold')
            slider.valtext.set_color('#FFD700')
            slider.valtext.set_fontsize(10)
            slider.valtext.set_fontweight('bold')
        
        # --- BUTTON & HELP ZONE (bottom) ---
        
        # Add reset button (y: 0.02-0.06)
        ax_reset = self.fig.add_axes([0.72, 0.020, 0.15, 0.045])
        from matplotlib.widgets import Button
        self.btn_reset = Button(ax_reset, 'RESET', color='#1a2f3f', hovercolor='#2a4f5f')
        self.btn_reset.label.set_color('#00FFE0')
        self.btn_reset.label.set_fontsize(11)
        self.btn_reset.label.set_fontweight('bold')
        self.btn_reset.on_clicked(self.reset_sliders)
        
        # Add help box at very bottom (y: 0.003)
        help_text = "CONTROLS: Drag to Rotate | Scroll to Zoom | [R] Reset | Close to Exit"
        self.fig.text(0.5, 0.003, help_text, fontsize=8, ha='center', color='#00FFE0',
                     bbox=dict(boxstyle='round,pad=0.3', facecolor='#1a2a3a', 
                              edgecolor='#00FFE0', linewidth=1.5, alpha=0.9),
                     fontweight='bold')
        
        self.slider_n.on_changed(self.on_slider_change)
        self.slider_l.on_changed(self.on_slider_change)
        self.slider_m.on_changed(self.on_slider_change)
        
        # Connect keyboard events
        self.fig.canvas.mpl_connect('key_press_event', self.on_key_press)
        
        # Initial plot
        self.scatter = None
        self.update_orbital()
        
        plt.show()
    
    def reset_sliders(self, event):
        """Reset sliders to default values"""
        self.slider_n.set_val(2)
        self.slider_l.set_val(0)
        self.slider_m.set_val(0)
    
    def on_key_press(self, event):
        """Handle keyboard shortcuts"""
        if event.key == 'r':
            self.reset_sliders(None)
    
    def validate_quantum_numbers(self, n, l, m):
        """Ensure quantum numbers follow proper constraints"""
        n = max(1, min(int(n), 5))
        l = max(0, min(int(l), n - 1))
        m = max(-l, min(int(m), l))
        return n, l, m
    
    def on_slider_change(self, val):
        """Handle slider changes with proper constraints"""
        if self.updating:
            return
        
        self.updating = True
        try:
            # Get current slider values
            n = int(self.slider_n.val)
            l = int(self.slider_l.val)
            m = int(self.slider_m.val)
            
            # Validate and constrain
            n, l, m = self.validate_quantum_numbers(n, l, m)
            
            # Update sliders to constrained values
            if int(self.slider_n.val) != n:
                self.slider_n.set_val(n)
            if int(self.slider_l.val) != l:
                self.slider_l.set_val(l)
            if int(self.slider_m.val) != m:
                self.slider_m.set_val(m)
            
            # Update the visualization
            self.update_orbital()
        finally:
            self.updating = False
    
    def hydrogen_wavefunction(self, r, theta, phi, n, l, m):
        """
        Calculate hydrogen atom wavefunction probability density
        Uses proper quantum mechanical formulation
        """
        a0 = 1.0  # Bohr radius (atomic units)
        
        # Avoid division by zero and numerical issues
        r = np.atleast_1d(r)
        theta = np.atleast_1d(theta)
        phi = np.atleast_1d(phi)
        
        rho = 2.0 * r / (n * a0)
        rho = np.clip(rho, 1e-6, 150)
        
        # Radial wavefunction
        try:
            L = genlaguerre(n - l - 1, 2 * l + 1)
            prefactor = np.sqrt((2.0 / n) ** 3 * math.factorial(n - l - 1) / 
                              (2 * n * math.factorial(n + l)))
            radial = prefactor * np.exp(-rho / 2.0) * (rho ** l) * L(rho)
            radial = np.real(radial)
        except:
            radial = np.exp(-rho / 2.0) * (rho ** l)
        
        # Angular wavefunction
        try:
            P = legendre(l)
            angular_mag = np.sqrt((2 * l + 1) / (4 * np.pi) * 
                                 math.factorial(l - abs(m)) / math.factorial(l + abs(m)))
            angular = angular_mag * P(np.cos(theta))
        except:
            angular = np.ones_like(theta)
        
        # Total wavefunction amplitude (angular part oscillates with m, but we take |ψ|²)
        psi_total = radial * angular
        
        # Probability density (always real and positive)
        prob_density = np.abs(psi_total) ** 2
        
        return np.real(prob_density)
    
    def generate_orbital_data(self, n, l, m, samples=60):
        """Generate 3D point cloud for orbital - sample full 3D space"""
        # Sample all angles uniformly
        theta_samples = int(samples * 0.7)
        phi_samples = int(samples * 0.7)
        
        # Using spherical coordinates: sample all angles, vary radius
        theta = np.linspace(0, np.pi, theta_samples)
        phi = np.linspace(0, 2 * np.pi, phi_samples)
        
        # Radial extent - depends on n
        r_max = 15 + 2 * n
        r = np.linspace(0.01, r_max, samples)
        
        # Create meshgrid for all combinations
        r_grid, theta_grid, phi_grid = np.meshgrid(r, theta, phi, indexing='ij')
        
        # Convert to Cartesian
        x = r_grid * np.sin(theta_grid) * np.cos(phi_grid)
        y = r_grid * np.sin(theta_grid) * np.sin(phi_grid)
        z = r_grid * np.cos(theta_grid)
        
        # Calculate wavefunction values
        psi_values = self.hydrogen_wavefunction(r_grid, theta_grid, phi_grid, n, l, m)
        
        # Flatten arrays
        x_flat = x.flatten()
        y_flat = y.flatten()
        z_flat = z.flatten()
        psi_flat = psi_values.flatten()
        
        # Filter by threshold to show orbital shape clearly - increased for better contrast
        threshold = np.max(psi_flat) * 0.10  # Lower threshold for more visible points
        mask = psi_flat > threshold
        
        x_filtered = x_flat[mask]
        y_filtered = y_flat[mask]
        z_filtered = z_flat[mask]
        colors_filtered = psi_flat[mask]
        
        # If too many points, subsample
        if len(x_filtered) > 20000:
            indices = np.random.choice(len(x_filtered), 20000, replace=False)
            x_filtered = x_filtered[indices]
            y_filtered = y_filtered[indices]
            z_filtered = z_filtered[indices]
            colors_filtered = colors_filtered[indices]
        
        return x_filtered, y_filtered, z_filtered, colors_filtered
    
    def update_orbital(self):
        """Update the orbital visualization"""
        # Get and validate slider values
        n = int(self.slider_n.val)
        l = int(self.slider_l.val)
        m = int(self.slider_m.val)
        
        n, l, m = self.validate_quantum_numbers(n, l, m)
        
        # Only update if values actually changed
        if (n, l, m) == (self.n, self.l, self.m) and hasattr(self, '_plotted'):
            return
        
        self.n, self.l, self.m = n, l, m
        self._plotted = True
        
        # Clear 3D plot
        self.ax3d.clear()
        self.ax3d.set_facecolor('#0f1419')
        
        # Generate orbital data
        x, y, z, colors = self.generate_orbital_data(n, l, m, samples=65)
        
        # Plot with high-contrast colormap and larger points
        if len(x) > 100:
            scatter = self.ax3d.scatter(x, y, z, c=colors, cmap='plasma', 
                                       s=30, alpha=0.75, edgecolors='none',
                                       norm=Normalize(vmin=np.min(colors), vmax=np.max(colors)),
                                       depthshade=True, rasterized=True)
        
        # Set equal aspect and limits
        scale = 15 + 2 * n
        self.ax3d.set_xlim(-scale, scale)
        self.ax3d.set_ylim(-scale, scale)
        self.ax3d.set_zlim(-scale, scale)
        
        # Customize grid and panes with improved styling
        self.ax3d.xaxis.pane.fill = False
        self.ax3d.yaxis.pane.fill = False
        self.ax3d.zaxis.pane.fill = False
        
        self.ax3d.xaxis.pane.set_edgecolor('#1a3a4a')
        self.ax3d.yaxis.pane.set_edgecolor('#1a3a4a')
        self.ax3d.zaxis.pane.set_edgecolor('#1a3a4a')
        
        self.ax3d.xaxis.pane.set_linewidth(0.8)
        self.ax3d.yaxis.pane.set_linewidth(0.8)
        self.ax3d.zaxis.pane.set_linewidth(0.8)
        
        # Remove all axis labels and ticks
        self.ax3d.set_xlabel('')
        self.ax3d.set_ylabel('')
        self.ax3d.set_zlabel('')
        
        # Hide tick labels
        self.ax3d.set_xticklabels([])
        self.ax3d.set_yticklabels([])
        self.ax3d.set_zticklabels([])
        
        # Remove grids
        self.ax3d.grid(False)
        
        # Update info panel with constraints and orbital info
        self.update_info_panel()
        
        self.fig.canvas.draw_idle()
    
    def update_info_panel(self):
        """Update information display on right side"""
        self.ax_info.clear()
        self.ax_info.axis('off')
        self.ax_info.set_facecolor('#0a0e1a')
        
        orbital_name = self.get_orbital_name()
        orbital_desc = self.get_orbital_description()
        electron_count = self.get_electron_count()
        
        info_text = f"""┌─────────────────────────┐
│   QUANTUM NUMBERS       │
├─────────────────────────┤
│  n = {self.n:<19} │
│  l = {self.l:<19} │
│  m = {self.m:<19} │
└─────────────────────────┘

┌─────────────────────────┐
│   ORBITAL PROPERTIES    │
├─────────────────────────┤
│  Type: {orbital_name:<16}│
│  Shape: {orbital_desc:<14}│
│  E-Capacity: {electron_count:<12}│
│  Radial Nodes: {self.n - self.l - 1:<10}│
│  Angular Nodes: {self.l:<10}│
└─────────────────────────┘

┌─────────────────────────┐
│     CONSTRAINTS         │
├─────────────────────────┤
│  n: 1 → 5               │
│  l: 0 → {self.n-1:<15} │
│  m: {-self.l} → {self.l:<14} │
│  l < n, |m| ≤ l        │
└─────────────────────────┘

┌─────────────────────────┐
│   ENERGY INFORMATION    │
├─────────────────────────┤
│  Shell: n = {self.n:<14} │
│  Subshell: {self.n}{['s','p','d','f','g'][self.l]:<17} │
│  Min Distance: {0.53 * self.n**2:.1f} pm     │
└─────────────────────────┘"""
        
        self.ax_info.text(0.08, 0.96, info_text, fontsize=8,
                         family='monospace', fontweight='bold',
                         transform=self.ax_info.transAxes,
                         verticalalignment='top', horizontalalignment='left',
                         color='#00FFE0',
                         bbox=dict(boxstyle='round,pad=1.0',
                         facecolor='#0f1a25', edgecolor='#00FFE0', 
                         linewidth=1.2, alpha=0.8))
    
    def get_orbital_name(self):
        """Get orbital name (like 1s, 2p, 3d, etc.)"""
        orbital_symbols = {0: 's', 1: 'p', 2: 'd', 3: 'f', 4: 'g'}
        symbol = orbital_symbols.get(self.l, '?')
        return f"{self.n}{symbol}"
    
    def get_orbital_description(self):
        """Get orbital shape description"""
        descriptions = {
            's': "Spherical",
            'p': "Dumbbell (2 lobes)",
            'd': "Cloverleaf (4 lobes)",
            'f': "Complex (8 lobes)",
        }
        symbol = {0: 's', 1: 'p', 2: 'd', 3: 'f', 4: 'g'}.get(self.l, '?')
        return descriptions.get(symbol, "Complex")
    
    def get_electron_count(self):
        """Get max electrons in this orbital"""
        return 2 * (2 * self.l + 1)

if __name__ == "__main__":
    visualizer = AtomicOrbitalVisualizer()