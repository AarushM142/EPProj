import React, { useMemo } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';

import { Text } from '@react-three/drei';

const OrbitalViewer = ({ data }) => {
  const points = useMemo(() => {
    if (!data || !data.x) return null;

    const { x, y, z, intensities } = data;
    const count = x.length;
    
    const positions = new Float32Array(count * 3);
    const colors = new Float32Array(count * 3);
    
    for (let i = 0; i < count; i++) {
      positions[i * 3] = x[i];
      positions[i * 3 + 1] = y[i];
      positions[i * 3 + 2] = z[i];
      
      // Map intensity to "Plasma" colormap
      // Low: Purple [0.5, 0, 0.5]
      // High: Electric Cyan [0, 1, 1]
      const t = intensities[i];
      
      // Radiant colormap interpolation (Purple -> Blue -> Cyan)
      colors[i * 3] = 0.4 * (1 - t) + 0.0 * t;     // R
      colors[i * 3 + 1] = 0.1 * (1 - t) + 0.9 * t; // G
      colors[i * 3 + 2] = 0.9 * (1 - t) + 1.0 * t; // B
    }
    
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    
    return geometry;
  }, [data]);

  const pointsRef = React.useRef();

  // Gentle shimmer (disabled auto-rotation for clearer spatial reference)
  useFrame((state) => {
    if (pointsRef.current) {
      // Quantum shimmer effect
      const s = 1 + Math.sin(state.clock.elapsedTime * 2) * 0.05;
      pointsRef.current.scale.set(s, s, s);
    }
  });

  if (!points) return null;

  return (
    <group>
      {/* Reference Axes: X (Red), Y (Green), Z (Blue) */}
      <axesHelper args={[40]} />
      
      {/* Axis Labels (Only positive to reduce clutter) */}
      <Text position={[22, 0, 0]} color="#ff4444" fontSize={2}>+X</Text>
      <Text position={[0, 22, 0]} color="#44ff44" fontSize={2}>+Y</Text>
      <Text position={[0, 0, 22]} color="#4444ff" fontSize={2}>+Z</Text>

      {/* Reference Planes (Minimalist Sparse Grids) */}
      {/* 6 divisions means lines every 10 units. Prevents visual noise. */}
      {/* ZX Plane (Floor) */}
      <gridHelper args={[60, 6, '#1a2b3c', '#0c141d']} />
      
      {/* XY Plane (Back wall) */}
      <gridHelper args={[60, 6, '#1a2b3c', '#0c141d']} rotation={[Math.PI / 2, 0, 0]} />
      
      {/* YZ Plane (Side wall) */}
      <gridHelper args={[60, 6, '#1a2b3c', '#0c141d']} rotation={[0, 0, Math.PI / 2]} />

      <points ref={pointsRef}>
        <primitive object={points} attach="geometry" />
        <pointsMaterial 
          size={0.12} 
          vertexColors 
          transparent 
          opacity={0.6} 
          sizeAttenuation={true} 
          blending={THREE.AdditiveBlending}
          depthWrite={false}
        />
      </points>
    </group>
  );
};

export default OrbitalViewer;
