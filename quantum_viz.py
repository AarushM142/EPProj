import sys
import numpy as np
import pyqtgraph as pg
import pyqtgraph.opengl as gl
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QSlider, QLabel, QFrame, QPushButton)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QFont, QLinearGradient
from math_engine import QuantumEngine

# Custom scientific aesthetic
DARK_BG = "#050a12"
CARD_BG = "#0f1a25"
ACCENT_CYAN = "#00FFE0"
ACCENT_BLUE = "#00D9FF"
TEXT_COLOR = "#E0F7FA"

STYLE_SHEET = f"""
QMainWindow {{
    background-color: {DARK_BG};
}}
QFrame#sidebar {{
    background-color: {CARD_BG};
    border-left: 2px solid {ACCENT_CYAN};
    min-width: 300px;
}}
QFrame#bottom_bar {{
    background-color: {CARD_BG};
    border-top: 2px solid {ACCENT_CYAN};
    min-height: 120px;
}}
QLabel {{
    color: {TEXT_COLOR};
    font-family: 'Segoe UI', sans-serif;
}}
QLabel#title {{
    font-size: 20px;
    font-weight: bold;
    color: {ACCENT_CYAN};
    margin: 10px;
}}
QLabel#info_label {{
    font-size: 14px;
    margin: 5px;
}}
QSlider::groove:horizontal {{
    border: 1px solid #1a3a4a;
    height: 8px;
    background: #1a2a3a;
    margin: 2px 0;
    border-radius: 4px;
}}
QSlider::handle:horizontal {{
    background: {ACCENT_CYAN};
    border: 1px solid #00D9FF;
    width: 18px;
    margin: -5px 0;
    border-radius: 9px;
}}
QPushButton {{
    background-color: #1a2f3f;
    color: {ACCENT_CYAN};
    border: 1px solid {ACCENT_CYAN};
    border-radius: 5px;
    padding: 8px;
    font-weight: bold;
}}
QPushButton:hover {{
    background-color: {ACCENT_CYAN};
    color: {DARK_BG};
}}
"""

class OrbitalVisualizer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Quantum Orbital Simulator")
        self.resize(1400, 900)
        
        self.engine = QuantumEngine()
        self.n = 2
        self.l = 0
        self.m = 0
        
        self.init_ui()
        self.setStyleSheet(STYLE_SHEET)
        
        # Initial Plot
        self.update_visualization()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 1. Top Section (Vis + Sidebar)
        top_section = QWidget()
        top_layout = QHBoxLayout(top_section)
        top_layout.setContentsMargins(10, 10, 10, 10)
        top_layout.setSpacing(10)
        
        # 3D Canvas
        self.canvas = gl.GLViewWidget()
        self.canvas.setBackgroundColor(QColor(DARK_BG))
        self.canvas.setCameraPosition(distance=40)
        
        # Grid
        grid = gl.GLGridItem()
        grid.setSize(80, 80)
        grid.setSpacing(10, 10)
        grid.setColor(QColor(26, 58, 74, 100)) # Subtle blue grid
        self.canvas.addItem(grid)
        
        self.scatter = gl.GLScatterPlotItem()
        self.canvas.addItem(self.scatter)
        
        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        
        title_label = QLabel("ATOMIC ORBITAL")
        title_label.setObjectName("title")
        sidebar_layout.addWidget(title_label)
        
        self.info_panel = QLabel()
        self.info_panel.setObjectName("info_label")
        self.info_panel.setAlignment(Qt.AlignmentFlag.AlignTop)
        sidebar_layout.addWidget(self.info_panel)
        
        sidebar_layout.addStretch()
        
        reset_btn = QPushButton("RESET SIMULATION")
        reset_btn.clicked.connect(self.reset_params)
        sidebar_layout.addWidget(reset_btn)
        
        top_layout.addWidget(self.canvas, 65)
        top_layout.addWidget(sidebar, 35)
        
        # 2. Bottom Section (Sliders)
        bottom_bar = QFrame()
        bottom_bar.setObjectName("bottom_bar")
        bottom_layout = QHBoxLayout(bottom_bar)
        
        # N Slider
        n_container = self.create_slider_group("Principal (n)", 1, 5, 2, self.on_n_changed)
        self.slider_n = n_container['slider']
        self.label_n = n_container['value_label']
        
        # L Slider
        l_container = self.create_slider_group("Azimuthal (l)", 0, 4, 0, self.on_l_changed)
        self.slider_l = l_container['slider']
        self.label_l = l_container['value_label']
        
        # M Slider
        m_container = self.create_slider_group("Magnetic (m)", -4, 4, 0, self.on_m_changed)
        self.slider_m = m_container['slider']
        self.label_m = m_container['value_label']
        
        bottom_layout.addWidget(n_container['widget'])
        bottom_layout.addWidget(l_container['widget'])
        bottom_layout.addWidget(m_container['widget'])
        
        main_layout.addWidget(top_section, 80)
        main_layout.addWidget(bottom_bar, 20)

    def create_slider_group(self, name, min_val, max_val, init_val, callback):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        header_layout = QHBoxLayout()
        name_label = QLabel(name)
        name_label.setStyleSheet("font-weight: bold; color: " + ACCENT_BLUE)
        val_label = QLabel(str(init_val))
        val_label.setStyleSheet("color: " + ACCENT_CYAN + "; font-weight: bold;")
        header_layout.addWidget(name_label)
        header_layout.addStretch()
        header_layout.addWidget(val_label)
        
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(min_val, max_val)
        slider.setValue(init_val)
        slider.valueChanged.connect(lambda v: [val_label.setText(str(v)), callback(v)])
        
        layout.addLayout(header_layout)
        layout.addWidget(slider)
        
        return {'widget': widget, 'slider': slider, 'value_label': val_label}

    def on_n_changed(self, val):
        self.n = val
        # Update L constraints: l < n
        self.slider_l.blockSignals(True)
        self.slider_l.setMaximum(self.n - 1)
        if self.l > self.n - 1:
            self.l = self.n - 1
            self.slider_l.setValue(self.l)
            self.label_l.setText(str(self.l))
        self.slider_l.blockSignals(False)
        self.on_l_changed(self.l)

    def on_l_changed(self, val):
        self.l = val
        # Update M constraints: |m| <= l
        self.slider_m.blockSignals(True)
        self.slider_m.setRange(-self.l, self.l)
        if abs(self.m) > self.l:
            self.m = 0
            self.slider_m.setValue(0)
            self.label_m.setText("0")
        self.slider_m.blockSignals(False)
        self.update_visualization()

    def on_m_changed(self, val):
        self.m = val
        self.update_visualization()

    def reset_params(self):
        self.slider_n.setValue(2)
        self.on_n_changed(2)

    def get_plasma_color(self, t):
        """Simple plasma-like mapping: low=Purple, mid=Red, high=Yellow/Cyan"""
        # t is 0.0 to 1.0
        # Color points based on intensity
        r = int(255 * (0.5 + 0.5 * np.cos(3.0 * t + 0.0)))
        g = int(255 * (0.5 + 0.5 * np.cos(3.0 * t + 2.0)))
        b = int(255 * (0.5 + 0.5 * np.cos(3.0 * t + 4.0)))
        
        # Specifically for Scientific vibe: Cyan/Neon influence
        # Normalize intensity for better contrast
        alpha = int(100 + 155 * t)
        return [r, g, b, alpha]

    def update_visualization(self):
        # Generate data
        x, y, z, intensities = self.engine.generate_point_cloud(self.n, self.l, self.m)
        
        # Prepare colors (Plasma gradientish)
        # Normalize intensities for colormap
        if len(intensities) > 0:
            norm_int = (intensities - np.min(intensities)) / (np.max(intensities) - np.min(intensities) + 1e-10)
        else:
            norm_int = intensities
            
        colors = np.zeros((len(x), 4))
        for i in range(len(x)):
            # Map low intensity to purple, high to neon cyan/yellow
            t = norm_int[i]
            colors[i] = [
                0.2 + 0.8 * t,          # R increases with intensity
                0.5 * t + 0.5 * (t > 0.5), # G boosts at high intensity
                0.8 - 0.5 * t,          # B high at low intensity (purple)
                0.2 + 0.5 * t           # Alpha increases
            ]
        
        # Update scatter plot
        self.scatter.setData(pos=np.vstack([x, y, z]).T, color=colors, size=2)
        
        # Update Info Panel
        self.update_info_text()

    def update_info_text(self):
        orbital_symbols = {0: 's', 1: 'p', 2: 'd', 3: 'f'}
        symbol = orbital_symbols.get(self.l, 'g')
        name = f"{self.n}{symbol}"
        
        shapes = {
            's': "Spherical",
            'p': "Dumbbell-shaped",
            'd': "Cloverleaf / Multilobed",
            'f': "Complex / Eight-lobed"
        }
        shape_desc = shapes.get(symbol, "Complex Pattern")
        
        info = f"""
<p style='font-size: 16px; color: {ACCENT_CYAN};'><b>{name} ORBITAL</b></p>
<hr style='border: 1px solid #1a3a4a;'>
<br>
<b>QUANTUM STATE:</b><br>
n = {self.n} (Principal Shell)<br>
l = {self.l} (Subshell)<br>
m = {self.m} (Orientation)<br>
<br>
<b>PROPERTIES:</b><br>
Type: {name}<br>
Shape: {shape_desc}<br>
Capacity: {2 * (2 * self.l + 1)} electrons<br>
Radial Nodes: {self.n - self.l - 1}<br>
Angular Nodes: {self.l}<br>
<br>
<b>SCIENTIFIC CONTEXT:</b><br>
The cloud represents the 3D volume <br> 
where the electron has a &gt;90% <br>
probability of being found.<br>
<br>
The color intensity correlates to <br>
|&psi;|&sup2; (Probability Density).
<br><br>
<i>Drag to Rotate | Scroll to Zoom</i>
"""
        self.info_panel.setText(info)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = OrbitalVisualizer()
    window.show()
    sys.exit(app.exec())
