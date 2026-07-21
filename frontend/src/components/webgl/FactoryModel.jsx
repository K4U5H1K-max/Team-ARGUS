import React, { useRef, useMemo, useState, useEffect } from 'react'
import { useFrame } from '@react-three/fiber'
import { Html } from '@react-three/drei'
import { useStore } from '../../store/useStore'
import * as THREE from 'three'

export default function FactoryModel() {
  const progress = useStore((state) => state.progress)
  const view = useStore((state) => state.view)
  const activeTab = useStore((state) => state.activeTab)
  const selectedContext = useStore((state) => state.selectedContext)
  const setSelectedContext = useStore((state) => state.setSelectedContext)
  
  const [hoveredNode, setHoveredNode] = useState(null) // null | string (id)

  // Cursor change on hover
  useEffect(() => {
    if (view === 'dashboard' && activeTab === 'twin') {
      document.body.style.cursor = hoveredNode ? 'pointer' : 'auto'
    } else {
      document.body.style.cursor = 'auto'
    }
    return () => {
      document.body.style.cursor = 'auto'
    }
  }, [hoveredNode, view, activeTab])

  // PBR Materials & Luminous Industrial Guidance Ring Palette
  const materials = useMemo(() => {
    return {
      solid: new THREE.MeshStandardMaterial({
        color: '#1E2228',
        roughness: 0.35,
        metalness: 0.85,
      }),
      solidDark: new THREE.MeshStandardMaterial({
        color: '#0E1013',
        roughness: 0.25,
        metalness: 0.9,
      }),
      danger: new THREE.MeshStandardMaterial({
        color: '#FF4A4A',
        emissive: '#FF4A4A',
        emissiveIntensity: 0,
        roughness: 0.3,
        metalness: 0.7,
      }),
      baseRingCore: new THREE.MeshStandardMaterial({
        color: '#39FF88',
        emissive: '#39FF88',
        emissiveIntensity: 2.2,
        roughness: 0.1,
        metalness: 0.4,
        transparent: true,
        opacity: 0.95,
      }),
      baseRingGlow: new THREE.MeshBasicMaterial({
        color: '#00FF7A',
        transparent: true,
        opacity: 0.35,
        side: THREE.DoubleSide,
        blending: THREE.AdditiveBlending,
      }),
      baseRingEdge: new THREE.MeshBasicMaterial({
        color: '#7CFFC4',
        transparent: true,
        opacity: 0.85,
        side: THREE.DoubleSide,
      }),
      rotaryOrange: new THREE.MeshStandardMaterial({
        color: '#FF8A00',
        emissive: '#FF8A00',
        emissiveIntensity: 0.8,
        roughness: 0.15,
        metalness: 0.9,
      })
    }
  }, [])

  const solidGroupRef = useRef()

  useFrame(() => {
    // Dissolve logic for Scene 11 (progress > 0.84)
    if (solidGroupRef.current) {
      let opacity = 1
      if (view === 'dashboard') {
        opacity = 1
      } else if (progress > 0.84) {
        opacity = Math.max(0, 1 - (progress - 0.84) * 8)
      }
      
      solidGroupRef.current.traverse((child) => {
        if (child.isMesh && child.material) {
          child.material.transparent = true
          child.material.opacity = opacity
          
          // Add a subtle upward float during dissolve
          if (view !== 'dashboard' && progress > 0.84) {
             child.position.y += 0.02 * (1 - opacity)
          } else {
             if (child.userData.originalY !== undefined) {
               child.position.y = THREE.MathUtils.lerp(child.position.y, child.userData.originalY, 0.1)
             } else {
               child.userData.originalY = child.position.y
             }
          }
        }
      })
    }
  })

  // Pre-calculated machinery node positions
  const nodes = useMemo(() => {
    return [...Array(12)].map((_, i) => {
      const angle = (i / 12) * Math.PI * 2;
      const radius = i % 2 === 0 ? 8 : 6;
      const x = Math.cos(angle) * radius;
      const z = Math.sin(angle) * radius;
      const height = i % 2 === 0 ? 4 : 6;
      return { x, z, height, index: i }
    })
  }, [])

  // Resolve selection states
  const isCatalystSelected = selectedContext?.id === 'TANK-01' || selectedContext?.id === 'CORE-01';

  return (
    <group position={[0, -2, 0]}>
      {/* Selection outline visualizer for unified contexts */}
      <SelectionVisualizer selectedContext={selectedContext} nodes={nodes} />

      {/* Solid Geometry Group */}
      <group ref={solidGroupRef}>
        {/* Base Platform */}
        <mesh position={[0, -0.5, 0]} receiveShadow material={materials.solidDark}>
          <cylinderGeometry args={[14, 14, 1, 64]} />
        </mesh>
        
        {/* Inner Core: Central Catalyst Column */}
        <mesh 
          position={[0, 3, 0]} 
          castShadow 
          receiveShadow 
          material={materials.solid}
          onPointerOver={() => setHoveredNode('CORE-01')}
          onPointerOut={() => setHoveredNode(null)}
          onClick={(e) => {
            if (view === 'dashboard') {
              e.stopPropagation()
              setSelectedContext({
                type: 'machine',
                id: 'TANK-01',
                data: {
                  id: 'TANK-01',
                  name: 'Feedstock Storage (Tank-01)',
                  status: 'NOMINAL',
                  temp: '24.1°C',
                  pressure: '1.0 bar',
                  vibration: '0.2 mm/s',
                  health: 99,
                  rul: '45,000 Hours (99%)',
                  risk: '0.1%',
                  last: '2026-07-02',
                  fail: 'None',
                  action: 'Routine scheduled check next quarter.',
                  zone_id: 'Zone A - Catalyst'
                }
              })
            }
          }}
        >
          <cylinderGeometry args={[2.5, 2.5, 8, 32]} />
          
          {/* Floating HUD status indicator above Central Catalyst Column */}
          {view === 'dashboard' && activeTab === 'twin' && (
            <Html position={[0, 4.5, 0]} distanceFactor={15}>
              <div className={`html-hud-indicator ${isCatalystSelected ? 'active' : ''}`}>
                <div style={{ fontWeight: 'bold', color: 'var(--accent-ai)' }}>CORE-01 [NOMINAL]</div>
                <div>Temp: 24.1°C</div>
                <div>Pres: 1.0 bar</div>
              </div>
            </Html>
          )}
        </mesh>
        
        {/* Neon Green Luminous Industrial Guidance Ring System */}
        <group position={[0, -0.01, 0]} rotation={[Math.PI / 2, 0, 0]}>
          {/* Bright Core Ring (#39FF88) */}
          <mesh material={materials.baseRingCore}>
            <ringGeometry args={[3.2, 3.7, 96]} />
          </mesh>
          {/* Luminous Outer Glow Halo (#00FF7A) */}
          <mesh position={[0, 0, -0.001]} material={materials.baseRingGlow}>
            <ringGeometry args={[2.7, 4.3, 96]} />
          </mesh>
          {/* Inner Edge Highlight (#7CFFC4) */}
          <mesh position={[0, 0, 0.001]} material={materials.baseRingEdge}>
            <ringGeometry args={[3.18, 3.22, 96]} />
          </mesh>
          {/* Outer Edge Highlight (#7CFFC4) */}
          <mesh position={[0, 0, 0.001]} material={materials.baseRingEdge}>
            <ringGeometry args={[3.68, 3.72, 96]} />
          </mesh>
        </group>

        {/* Raised Luminous Torus Guidance Rings */}
        <mesh position={[0, 0.05, 0]} rotation={[Math.PI / 2, 0, 0]} material={materials.baseRingCore}>
          <torusGeometry args={[3.45, 0.08, 32, 100]} />
        </mesh>
        <mesh position={[0, 1, 0]} rotation={[Math.PI / 2, 0, 0]} material={materials.baseRingCore}>
          <torusGeometry args={[5, 0.15, 32, 100]} />
        </mesh>
        <mesh position={[0, 4, 0]} rotation={[Math.PI / 2, 0, 0]} material={materials.solidDark}>
          <torusGeometry args={[4, 0.2, 16, 100]} />
        </mesh>

        {/* Machinery Nodes */}
        {nodes.map((node) => (
          <PumpingStationNode 
            key={node.index} 
            node={node} 
            selectedContext={selectedContext} 
            view={view} 
            activeTab={activeTab} 
            setSelectedContext={setSelectedContext} 
            setHoveredNode={setHoveredNode} 
          />
        ))}

        {/* Dynamic Pipelines fluid flows */}
        <PipeFlowIndicators radius={5} height={1} color="#007CFF" />
        <PipeFlowIndicators radius={4} height={4} color="#EF4444" />

        {/* Dynamic Steam venting plumes */}
        <VentingSteamSystem position={[6, 4.3, 0]} color="#EF4444" />
        <VentingSteamSystem position={[Math.cos((5/12)*Math.PI*2)*6, 6.6, Math.sin((5/12)*Math.PI*2)*6]} color="#F59E0B" />

        {/* Floor Zone boundaries glow */}
        <ZoneFloorGlow position={[0, -0.4, 0]} radius={3.5} color="#10B981" />
        <ZoneFloorGlow position={[Math.cos((5/12)*Math.PI*2)*6, -0.4, Math.sin((5/12)*Math.PI*2)*6]} radius={3.0} color="#F59E0B" />
        <ZoneFloorGlow position={[6, -0.4, 0]} radius={2.5} color="#EF4444" />

        {/* Moving Safety Workers */}
        <WorkerNode3D 
          id="W-124" 
          name="R. Madhu" 
          role="Safety Operator" 
          startPos={[6, 0, 1.5]} 
          endPos={[8, 0, -1.5]} 
          selectedContext={selectedContext} 
          setSelectedContext={setSelectedContext} 
        />
        <WorkerNode3D 
          id="W-106" 
          name="K. Kaushik" 
          role="Maint Lead" 
          startPos={[Math.cos((5/12)*Math.PI*2)*6, 0, Math.sin((5/12)*Math.PI*2)*6]} 
          endPos={[-5, 0, -5]} 
          selectedContext={selectedContext} 
          setSelectedContext={setSelectedContext} 
        />

        {/* The Anomaly Node: Tank-04 */}
        <AnomalousNode materials={materials} progress={progress} position={[6, 3, 0]} hoveredNode={hoveredNode} setHoveredNode={setHoveredNode} />
      </group>


      {/* Digital Twin Overlays */}
      <DigitalTwinOverlay progress={progress} />
      
      {/* Dissolve Particles (Scene 11) */}
      <DissolveSystem progress={progress} />
    </group>
  )
}

function AnomalousNode({ materials, progress, position, setHoveredNode }) {
  const ref = useRef()
  const view = useStore((state) => state.view)
  const activeTab = useStore((state) => state.activeTab)
  const selectedContext = useStore((state) => state.selectedContext)
  const setSelectedContext = useStore((state) => state.setSelectedContext)
  
  useFrame((state) => {
    if (ref.current) {
      let intensity = 0;
      if (view === 'dashboard') {
        const time = state.clock.getElapsedTime()
        intensity = 0.4 + Math.sin(time * 5) * 0.4
      } else if (progress > 0.4 && progress < 0.6) {
        const peak = 0.47
        const p = Math.max(0, 1 - Math.abs(progress - peak) * 7);
        intensity = p * 4;
      }
      ref.current.material.emissiveIntensity = intensity;
    }
  })

  const isTankSelected = selectedContext?.id === 'TANK-04' || selectedContext?.id === 'RSK-104';

  return (
    <mesh 
      ref={ref} 
      position={position} 
      material={materials.danger}
      onPointerOver={() => setHoveredNode('TANK-04')}
      onPointerOut={() => setHoveredNode(null)}
      onClick={(e) => {
        if (view === 'dashboard') {
          e.stopPropagation()
          setSelectedContext({
            type: 'machine',
            id: 'TANK-04',
            data: {
              id: 'TANK-04',
              name: 'Thermal Reactor Vessel (Tank-04)',
              status: 'CRITICAL',
              temp: '142.4°C',
              pressure: '24.8 bar',
              vibration: '11.4 mm/s',
              health: 21,
              rul: '180 Hours (2.1%)',
              risk: '94.2%',
              last: '2026-07-15',
              fail: 'Thermal runaway leading to core structural rupture',
              recommendedAction: 'Emergency bypass: Trigger auxiliary cooling valves in Zone C and depressurize catalyst core.',
              zone_id: 'Zone C - Tank-04'
            }
          })
        }
      }}
    >
      <sphereGeometry args={[1.2, 32, 32]} />

      {/* Floating HUD status indicator above Reactor Tank-04 */}
      {view === 'dashboard' && activeTab === 'twin' && (
        <Html position={[0, 1.8, 0]} distanceFactor={15}>
          <div className={`html-hud-indicator danger ${isTankSelected ? 'active' : ''}`}>
            <div style={{ fontWeight: 'bold', color: 'var(--accent-danger)' }}>TANK-04 [CRITICAL]</div>
            <div>Temp: 142.4°C</div>
            <div>Pres: 24.8 bar</div>
          </div>
        </Html>
      )}
    </mesh>
  )
}

// 3D Selector outline showing colors depending on context type
function SelectionVisualizer({ selectedContext, nodes }) {
  const meshRef = useRef()
  
  useFrame((state) => {
    if (meshRef.current) {
      // Slow rotation for selected wireframe outlines
      meshRef.current.rotation.y = state.clock.getElapsedTime() * 0.5
      // Pulse animation
      const scale = 1.05 + Math.sin(state.clock.getElapsedTime() * 4) * 0.03
      meshRef.current.scale.set(scale, scale, scale)
    }
  })

  if (!selectedContext || !selectedContext.id) return null;

  const id = String(selectedContext.id).toUpperCase();
  let pos = new THREE.Vector3();
  let args = [2, 2, 2];
  let isBox = true;

  // Visual outline color resolver
  let color = '#007CFF'; // Blue Machine (default)
  if (selectedContext.type === 'sensor' || id.includes('SNSR-')) color = '#00FFFF'; // Cyan Sensor pulse
  if (selectedContext.type === 'worker') color = '#10B981'; // Green Worker indicator
  if (selectedContext.type === 'risk' || id.includes('RSK-')) color = '#EF4444'; // Red animated glow
  if (selectedContext.type === 'permit' || id.includes('PTW-')) color = '#F59E0B'; // Amber
  if (selectedContext.type === 'maintenance' || id.includes('MAINT-')) color = '#8B5CF6'; // Purple

  // Coordinate mapper
  if (id.includes('TANK-04') || id.includes('104') || id.includes('ZONE C') || id.includes('VALVE-12')) {
    pos.set(6, 3, 0);
    isBox = false; // Sphere for tank-04
    args = [1.5, 16, 16];
  } else if (id.includes('CORE-01') || id.includes('TANK-01') || id.includes('PIPE-A') || id.includes('VALVE-01') || id.includes('ZONE A')) {
    pos.set(0, 3, 0);
    args = [3, 9, 3]; // Cylindrical outline
  } else {
    // Map numerical pump nodes
    const num = parseInt(id.replace(/\D/g, ''));
    if (!isNaN(num) && num > 0) {
      const idx = (num - 1) % 12;
      const node = nodes[idx];
      if (node) {
        pos.set(node.x, node.height/2, node.z);
        args = [2.0, node.height + 0.5, 2.0];
      }
    } else {
      // Default fallback
      return null;
    }
  }

  return (
    <mesh ref={meshRef} position={pos}>
      {isBox ? (
        <boxGeometry args={args} />
      ) : (
        <sphereGeometry args={args} />
      )}
      <meshBasicMaterial color={color} wireframe transparent opacity={0.65} depthWrite={false} />
    </mesh>
  )
}

function DigitalTwinOverlay({ progress }) {
  const groupRef = useRef()
  const view = useStore((state) => state.view)
  
  useFrame(() => {
    if (groupRef.current) {
      let opacity = 0;
      if (view === 'dashboard') {
        opacity = 1.0;
      } else {
        if (progress >= 0.26) {
          opacity = Math.min(1, (progress - 0.26) * 10);
        }
        if (progress > 0.85) {
          opacity *= Math.max(0, 1 - (progress - 0.85) * 8);
        }
      }
      
      groupRef.current.traverse(child => {
        if (child.isMesh && child.material) {
          child.material.opacity = opacity * 0.35;
        }
      })
    }
  })

  return (
    <group ref={groupRef}>
      <mesh position={[0, 3, 0]}>
        <cylinderGeometry args={[2.55, 2.55, 8.1, 16]} />
        <meshBasicMaterial color="#5DAEFF" wireframe transparent opacity={0} depthWrite={false} />
      </mesh>
      
      {[...Array(12)].map((_, i) => {
        const angle = (i / 12) * Math.PI * 2;
        const radius = i % 2 === 0 ? 8 : 6;
        const x = Math.cos(angle) * radius;
        const z = Math.sin(angle) * radius;
        const height = i % 2 === 0 ? 4 : 6;
        return (
          <mesh key={i} position={[x, height/2, z]}>
            <boxGeometry args={[1.6, height + 0.1, 1.6]} />
            <meshBasicMaterial color="#5DAEFF" wireframe transparent opacity={0} depthWrite={false} />
          </mesh>
        )
      })}
    </group>
  )
}

function DissolveSystem({ progress }) {
  const pointsRef = useRef()
  const view = useStore((state) => state.view)
  
  const particleCount = 3000;
  const positions = useMemo(() => {
    const pos = new Float32Array(particleCount * 3)
    for(let i=0; i<particleCount; i++) {
      const r = Math.random() * 12
      const theta = Math.random() * Math.PI * 2
      pos[i*3] = Math.cos(theta) * r
      pos[i*3+1] = Math.random() * 8
      pos[i*3+2] = Math.sin(theta) * r
    }
    return pos
  }, [])

  useFrame(() => {
    if (pointsRef.current) {
      let opacity = 0;
      if (view === 'dashboard') {
        opacity = 0;
      } else if (progress > 0.84) {
        opacity = Math.min(1, (progress - 0.84) * 8);
      }
      pointsRef.current.material.opacity = opacity;
      
      if (opacity > 0) {
        pointsRef.current.rotation.y += 0.002;
        const positions = pointsRef.current.geometry.attributes.position.array;
        for(let i=0; i<particleCount; i++) {
          positions[i*3+1] += 0.015; 
          if (positions[i*3+1] > 20) positions[i*3+1] = 0; 
        }
        pointsRef.current.geometry.attributes.position.needsUpdate = true;
      }
    }
  })

  return (
    <points ref={pointsRef}>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" count={particleCount} array={positions} itemSize={3} />
      </bufferGeometry>
      <pointsMaterial size={0.06} color="#5DAEFF" transparent opacity={0} sizeAttenuation depthWrite={false} blending={THREE.AdditiveBlending} />
    </points>
  )
}

// 3D Tiny status Led blinker
function StatusLed({ status, position }) {
  const ledRef = useRef()
  useFrame((state) => {
    if (ledRef.current) {
      const time = state.clock.getElapsedTime()
      const rate = status === 'CRITICAL' ? 8 : (status === 'WARNING' ? 4 : 2);
      const intensity = 0.2 + Math.sin(time * rate) * 0.8;
      ledRef.current.material.emissiveIntensity = intensity;
    }
  })

  let ledColor = '#10B981'; 
  if (status === 'WARNING') ledColor = '#F59E0B'; 
  if (status === 'CRITICAL') ledColor = '#EF4444'; 

  return (
    <mesh ref={ledRef} position={position}>
      <sphereGeometry args={[0.08, 8, 8]} />
      <meshStandardMaterial color={ledColor} emissive={ledColor} emissiveIntensity={1} />
    </mesh>
  )
}

// Rising steam particle generator for cooling tower and anomalous venting
function VentingSteamSystem({ position, color = '#FFFFFF' }) {
  const pointsRef = useRef()
  const particleCount = 60;
  
  const positions = useMemo(() => {
    const pos = new Float32Array(particleCount * 3)
    for(let i=0; i<particleCount; i++) {
      pos[i*3] = (Math.random() - 0.5) * 0.4 + position[0];
      pos[i*3+1] = Math.random() * 2 + position[1];
      pos[i*3+2] = (Math.random() - 0.5) * 0.4 + position[2];
    }
    return pos
  }, [position])

  useFrame(() => {
    if (pointsRef.current) {
      const array = pointsRef.current.geometry.attributes.position.array;
      for (let i = 0; i < particleCount; i++) {
        array[i*3+1] += 0.015; 
        array[i*3] += (Math.random() - 0.5) * 0.008; 
        if (array[i*3+1] > position[1] + 2.0) {
          array[i*3+1] = position[1]; 
          array[i*3] = (Math.random() - 0.5) * 0.4 + position[0];
        }
      }
      pointsRef.current.geometry.attributes.position.needsUpdate = true;
    }
  })

  return (
    <points ref={pointsRef}>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" count={particleCount} array={positions} itemSize={3} />
      </bufferGeometry>
      <pointsMaterial size={0.10} color={color} transparent opacity={0.25} sizeAttenuation depthWrite={false} blending={THREE.AdditiveBlending} />
    </points>
  )
}

// Pipe fluid flow indicators
function PipeFlowIndicators({ radius, height, color = '#00FFFF' }) {
  const groupRef = useRef()
  useFrame((state) => {
    if (groupRef.current) {
      groupRef.current.rotation.y = state.clock.getElapsedTime() * 0.3;
    }
  })
  return (
    <group ref={groupRef} position={[0, height, 0]}>
      {[0, 1, 2, 3, 4, 5].map(i => {
        const angle = (i / 6) * Math.PI * 2;
        const x = Math.cos(angle) * radius;
        const z = Math.sin(angle) * radius;
        return (
          <mesh key={i} position={[x, 0, z]}>
            <sphereGeometry args={[0.12, 8, 8]} />
            <meshBasicMaterial color={color} transparent opacity={0.7} />
          </mesh>
        )
      })}
    </group>
  )
}

// Floor area boundaries ring glow
function ZoneFloorGlow({ position, radius, color }) {
  return (
    <mesh position={position} rotation={[Math.PI / 2, 0, 0]}>
      <ringGeometry args={[radius - 0.15, radius, 48]} />
      <meshBasicMaterial color={color} transparent opacity={0.3} side={THREE.DoubleSide} />
    </mesh>
  )
}

// Mobile safety worker node
function WorkerNode3D({ id, name, role, startPos, endPos, selectedContext, setSelectedContext }) {
  const ref = useRef()
  const isSelected = selectedContext?.id === id;

  useFrame((state) => {
    if (ref.current) {
      const time = state.clock.getElapsedTime() * 0.08; 
      const t = (Math.sin(time) + 1) / 2; 
      
      const currentPos = new THREE.Vector3().lerpVectors(
        new THREE.Vector3(...startPos),
        new THREE.Vector3(...endPos),
        t
      );
      ref.current.position.copy(currentPos);
      ref.current.position.y += Math.abs(Math.sin(state.clock.getElapsedTime() * 3)) * 0.04;
    }
  })

  return (
    <group 
      ref={ref} 
      onClick={(e) => {
        e.stopPropagation();
        setSelectedContext({
          type: 'worker',
          id,
          data: { id, name, role, zone: 'Zone C - Tank-04', device: `Smartband #${id.replace(/\D/g, '')}` }
        });
      }}
    >
      <mesh position={[0, 0.4, 0]} castShadow>
        <cylinderGeometry args={[0.12, 0.12, 0.7, 16]} />
        <meshStandardMaterial color="#10B981" roughness={0.4} />
      </mesh>
      <mesh position={[0, 0.8, 0]}>
        <sphereGeometry args={[0.15, 16, 16, 0, Math.PI * 2, 0, Math.PI / 2]} />
        <meshStandardMaterial color="#F59E0B" emissive="#F59E0B" emissiveIntensity={0.6} />
      </mesh>
      {isSelected && (
        <mesh position={[0, 0.02, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[0.35, 0.02, 8, 32]} />
          <meshBasicMaterial color="#10B981" />
        </mesh>
      )}
    </group>
  )
}

function PumpingStationNode({ node, selectedContext, view, activeTab, setSelectedContext, setHoveredNode }) {
  const { x, z, height, index } = node
  const nodeName = `NODE-${index + 1}`
  const isNodeSelected = selectedContext?.id === (index === 5 ? 'PUMP-06' : `PUMP-${String(index + 1).padStart(2, '0')}`);
  
  const capRef = useRef()
  const groupRef = useRef()
  
  const status = index === 5 ? 'WARNING' : 'NOMINAL';
  
  useFrame((state) => {
    if (capRef.current) {
      const speed = status === 'WARNING' ? 3.0 : 1.0;
      capRef.current.rotation.y = state.clock.getElapsedTime() * speed * 2.5;
    }
    
    if (groupRef.current && status === 'WARNING') {
      const time = state.clock.getElapsedTime()
      groupRef.current.position.x = x + Math.sin(time * 40) * 0.015;
      groupRef.current.position.z = z + Math.cos(time * 40) * 0.015;
    }
  })
  
  return (
    <group 
      ref={groupRef}
      position={[x, height/2, z]}
      onPointerOver={() => setHoveredNode(nodeName)}
      onPointerOut={() => setHoveredNode(null)}
      onClick={(e) => {
        if (view === 'dashboard') {
          e.stopPropagation()
          const nodeObj = {
            id: index === 5 ? 'PUMP-06' : `PUMP-${String(index + 1).padStart(2, '0')}`,
            name: index === 5 ? 'Rig-12 Hydraulic Pump (Pump-06)' : `Pumping Station Node (Node-${index + 1})`,
            status: status,
            temp: index === 5 ? '88.2°C' : '38.2°C',
            pressure: index === 5 ? '4.8 bar' : '6.2 bar',
            vibration: index === 5 ? '7.8 mm/s' : '1.2 mm/s',
            health: index === 5 ? 68 : 99,
            rul: index === 5 ? '4,200 Hours' : '28,000 Hours',
            risk: index === 5 ? '14.2%' : '0.1%',
            last: '2026-06-22',
            fail: index === 5 ? 'Vibration displacement misalignment' : 'None',
            recommendedAction: index === 5 ? 'Calibrate pump shaft alignment.' : 'Routine check.',
            zone_id: index === 5 ? 'Zone B - Rig-12' : 'Zone A - Catalyst'
          };
          setSelectedContext({
            type: 'machine',
            id: nodeObj.id,
            data: nodeObj
          });
        }
      }}
    >
      <mesh castShadow receiveShadow>
        <boxGeometry args={[1.5, height, 1.5]} />
        <meshStandardMaterial 
          color={isNodeSelected ? '#007CFF' : (status === 'WARNING' ? '#2A2518' : '#16181B')} 
          roughness={0.3} 
          metalness={0.8} 
        />
      </mesh>
      
      <group ref={capRef} position={[0, height/2 + 0.3, 0]}>
        <mesh>
          <cylinderGeometry args={[0.5, 0.5, 0.2, 16]} />
          <meshStandardMaterial color="#0A0A0C" roughness={0.2} metalness={0.9} />
        </mesh>
        <mesh position={[0, 0.1, 0]}>
          <boxGeometry args={[1.2, 0.08, 0.12]} />
          <meshStandardMaterial color="#FF8A00" emissive="#FF8A00" emissiveIntensity={status === 'WARNING' ? 1.6 : 0.9} roughness={0.15} metalness={0.9} />
        </mesh>
        <mesh position={[0, 0.1, 0]} rotation={[0, Math.PI / 2, 0]}>
          <boxGeometry args={[1.2, 0.08, 0.12]} />
          <meshStandardMaterial color="#FF8A00" emissive="#FF8A00" emissiveIntensity={status === 'WARNING' ? 1.6 : 0.9} roughness={0.15} metalness={0.9} />
        </mesh>
      </group>

      <StatusLed status={status} position={[0.55, height/2 - 0.2, 0.55]} />

      {view === 'dashboard' && activeTab === 'twin' && index === 5 && (
        <Html position={[0, height/2 + 1.2, 0]} distanceFactor={15}>
          <div className={`html-hud-indicator warning ${isNodeSelected ? 'active' : ''}`}>
            <div style={{ fontWeight: 'bold', color: 'var(--accent-warning)' }}>NODE-06 [WARNING]</div>
            <div>Vibr: 7.8 mm/s</div>
            <div>Temp: 88.2°C</div>
          </div>
        </Html>
      )}
      {view === 'dashboard' && activeTab === 'twin' && index === 0 && (
        <Html position={[0, height/2 + 1.2, 0]} distanceFactor={15}>
          <div className={`html-hud-indicator ${isNodeSelected ? 'active' : ''}`}>
            <div style={{ fontWeight: 'bold', color: 'var(--accent-success)' }}>NODE-01 [NOMINAL]</div>
            <div>Vibr: 1.2 mm/s</div>
            <div>Temp: 38.2°C</div>
          </div>
        </Html>
      )}
    </group>
  );
}


