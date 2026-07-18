import React, { useRef, useEffect } from 'react'
import { useFrame } from '@react-three/fiber'
import { useStore } from '../../store/useStore'
import * as THREE from 'three'

// Helper to resolve 3D coordinates based on selected context ID
const getAssetCoordinates = (context) => {
  if (!context || !context.id) return null;
  
  const id = String(context.id).toUpperCase();
  
  // Reactor Tank-04 / Zone C / RSK-104 / SNSR-T104 / SNSR-P104 / VALVE-12 / PTW-804
  if (id.includes('TANK-04') || id.includes('104') || id.includes('ZONE C') || id.includes('VALVE-12') || id.includes('804')) {
    return {
      look: new THREE.Vector3(6, 3, 0),
      pos: new THREE.Vector3(12, 6, 8)
    };
  }
  
  // Central Column Core-01 / TANK-01 / PIPE-A / VALVE-01 / SNSR-G301 / ZONE A
  if (id.includes('CORE-01') || id.includes('TANK-01') || id.includes('PIPE-A') || id.includes('VALVE-01') || id.includes('G301') || id.includes('ZONE A')) {
    return {
      look: new THREE.Vector3(0, 3, 0),
      pos: new THREE.Vector3(10, 7, 10)
    };
  }

  // Node-06 / PUMP-06 / Rig-12 / RSK-202 / SNSR-V120 / SNSR-T202 / ZONE B
  if (id.includes('NODE-06') || id.includes('PUMP-06') || id.includes('RIG-12') || id.includes('202') || id.includes('V120') || id.includes('T202') || id.includes('ZONE B')) {
    const angle = (5 / 12) * Math.PI * 2;
    const radius = 6;
    const x = Math.cos(angle) * radius;
    const z = Math.sin(angle) * radius;
    return {
      look: new THREE.Vector3(x, 3, z),
      pos: new THREE.Vector3(x * 1.8, 7, z * 1.8)
    };
  }

  // Resolve by node indexes for other assets
  if (id.includes('NODE-') || id.includes('PUMP-') || id.includes('TANK-') || id.includes('VALVE-')) {
    const num = parseInt(id.replace(/\D/g, ''));
    if (!isNaN(num) && num > 0) {
      const idx = (num - 1) % 12;
      const angle = (idx / 12) * Math.PI * 2;
      const radius = idx % 2 === 0 ? 8 : 6;
      const x = Math.cos(angle) * radius;
      const z = Math.sin(angle) * radius;
      const height = idx % 2 === 0 ? 4 : 6;
      return {
        look: new THREE.Vector3(x, height/2, z),
        pos: new THREE.Vector3(x * 1.8, height/2 + 4, z * 1.8)
      };
    }
  }

  return null;
}

export default function CameraRig() {
  const progress = useStore((state) => state.progress)
  const view = useStore((state) => state.view)
  const activeTab = useStore((state) => state.activeTab)
  const selectedContext = useStore((state) => state.selectedContext)
  
  // Damped targets
  const currentPos = useRef(new THREE.Vector3(0, 2, 25))
  const currentLook = useRef(new THREE.Vector3(0, 2, 0))

  const lastSelectedId = useRef(null)

  // Track coordinates for selected assets
  const targetPos = useRef(new THREE.Vector3(0, 8, 20))
  const targetLook = useRef(new THREE.Vector3(0, 1.5, 0))

  // Update target coordinates if selected context changes
  useEffect(() => {
    if (view === 'dashboard' && activeTab === 'twin' && selectedContext) {
      if (selectedContext.id === lastSelectedId.current) return;
      lastSelectedId.current = selectedContext.id;
      
      const coords = getAssetCoordinates(selectedContext);
      if (coords) {
        targetPos.current.copy(coords.pos);
        targetLook.current.copy(coords.look);
      }
    }
  }, [selectedContext, view, activeTab]);

  useFrame((state) => {
    // If we are actively inspecting the 3D twin inside the dashboard tab,
    // let OrbitControls command the camera, but smoothly interpolate targets
    if (view === 'dashboard' && activeTab === 'twin') {
      if (state.controls) {
        // Smoothly pan OrbitControls target to focus on selected asset
        state.controls.target.lerp(targetLook.current, 0.05)
        // Smoothly fly camera to optimal viewing angle position
        state.camera.position.lerp(targetPos.current, 0.05)
        state.controls.update()
      } else {
        // Fallback smooth transition if OrbitControls are not ready
        currentPos.current.lerp(targetPos.current, 0.05)
        currentLook.current.lerp(targetLook.current, 0.05)
        state.camera.position.copy(currentPos.current)
        state.camera.lookAt(currentLook.current)
      }
      return
    }

    let calculatedPos = new THREE.Vector3()
    let calculatedLook = new THREE.Vector3(0, 2, 0)
    
    if (view === 'dashboard') {
      // Slow orbital rotate for active monitoring visual feed in dashboard mode
      const time = state.clock.getElapsedTime() * 0.08
      const radius = 20
      calculatedPos.set(Math.sin(time) * radius, 8, Math.cos(time) * radius)
      calculatedLook.set(0, 1.5, 0)
    } else {
      // Continuous 11-chapter cinematic spline equivalent (briefing scroll)
      if (progress < 0.08) {
        const p = progress / 0.08
        calculatedPos.set(0, 2, 25 - p * 5)
      } else if (progress < 0.17) {
        const p = (progress - 0.08) / 0.09
        calculatedPos.set(p * 10, 2 + p * 2, 20 - p * 5)
        calculatedLook.set(p * 2, 2, 0)
      } else if (progress < 0.25) {
        const p = (progress - 0.17) / 0.08
        calculatedPos.set(10 - p * 4, 4 - p * 2, 15 - p * 7)
        calculatedLook.set(2 + p * 2, 2, p * 4)
      } else if (progress < 0.34) {
        const p = (progress - 0.25) / 0.09
        calculatedPos.set(6 + p * 2, 2 + p * 4, 8)
        calculatedLook.set(4, 2, 4)
      } else if (progress < 0.42) {
        const p = (progress - 0.34) / 0.08
        calculatedPos.set(8, 6, 8 - p * 13)
        calculatedLook.set(4, 2, 4 - p * 4)
      } else if (progress < 0.50) {
        const p = (progress - 0.42) / 0.08
        calculatedPos.set(8 - p * 3.5, 6 - p * 3.5, -5 + p * 9.5)
        calculatedLook.set(4, 2, 0 + p * 4)
      } else if (progress < 0.59) {
        const p = (progress - 0.50) / 0.09
        const sp = p * p * (3 - 2 * p)
        calculatedPos.set(4.5 + sp * 5.5, 2.5 + sp * 5.5, 4.5 + sp * 5.5)
        calculatedLook.set(4 - sp * 4, 2, 4 - sp * 4)
      } else if (progress < 0.67) {
        const p = (progress - 0.59) / 0.08
        const sp = p * p * (3 - 2 * p)
        calculatedPos.set(10 - sp * 25, 8 + sp * 4, 10 - sp * 25)
        calculatedLook.set(0, 2 - sp * 2, 0)
      } else if (progress < 0.84) {
        const p = (progress - 0.67) / 0.17
        calculatedPos.set(-15 - p * 3, 12 + p * 3, -15 + p * 5)
        calculatedLook.set(0, 0, 0)
      } else {
        const p = (progress - 0.84) / 0.16
        calculatedPos.set(-18 - p * 2, 15 + p * 10, -10 + p * 10)
        calculatedLook.set(0, 0, 0)
      }
    }

    // Heavy damping for cinematic weight (simulates heavy camera equipment)
    currentPos.current.lerp(calculatedPos, 0.025)
    currentLook.current.lerp(calculatedLook, 0.025)

    state.camera.position.copy(currentPos.current)
    state.camera.lookAt(currentLook.current)
    
    // Add subtle cinematic dutch angle during the anomaly/tension phase
    let targetRoll = 0
    if (view !== 'dashboard' && progress > 0.4 && progress < 0.6) {
      const p = Math.max(0, 1 - Math.abs(progress - 0.47) * 7)
      targetRoll = p * 0.05
    }
    state.camera.rotation.z += (targetRoll - state.camera.rotation.z) * 0.03
  })

  return null
}
