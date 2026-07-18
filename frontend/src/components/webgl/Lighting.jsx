import React, { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { useStore } from '../../store/useStore'
import * as THREE from 'three'

export default function Lighting() {
  const progress = useStore((state) => state.progress)
  const view = useStore((state) => state.view)
  
  const ambientRef = useRef()
  const mainLightRef = useRef()
  const rimLightRef = useRef()
  const dangerLightRef = useRef()
  const twinLightRef = useRef()
  const greenRingLightRef = useRef()

  useFrame(() => {
    if (!ambientRef.current) return;
    
    let ambient = view === 'dashboard' ? 0.65 : 0.25
    let main = view === 'dashboard' ? 1.4 : 0
    let rim = view === 'dashboard' ? 2.2 : 1.0
    let danger = 0
    let twin = view === 'dashboard' ? 2.5 : 0
    let greenRing = view === 'dashboard' ? 4.0 : 2.0

    if (view !== 'dashboard') {
      if (progress > 0.08) {
        main = Math.min(1.5, (progress - 0.08) * 20)
      }
      if (progress > 0.43 && progress < 0.55) {
        const peak = 0.47
        danger = Math.max(0, 1 - Math.abs(progress - peak) * 10) * 8.0
      }
      if (progress > 0.55) {
        const p = Math.min(1, (progress - 0.55) * 10)
        twin = p * 4.0
        main = main * (1 - p)
      }
      if (progress > 0.85) {
        const p = Math.min(1, (progress - 0.85) * 10)
        ambient = 0.5 * p
        twin = twin * (1 - p * 0.5) 
      }
    }

    ambientRef.current.intensity = THREE.MathUtils.lerp(ambientRef.current.intensity, ambient, 0.05)
    mainLightRef.current.intensity = THREE.MathUtils.lerp(mainLightRef.current.intensity, main, 0.05)
    rimLightRef.current.intensity = THREE.MathUtils.lerp(rimLightRef.current.intensity, rim, 0.05)
    dangerLightRef.current.intensity = THREE.MathUtils.lerp(dangerLightRef.current.intensity, danger, 0.1)
    twinLightRef.current.intensity = THREE.MathUtils.lerp(twinLightRef.current.intensity, twin, 0.05)
    if (greenRingLightRef.current) {
      greenRingLightRef.current.intensity = THREE.MathUtils.lerp(greenRingLightRef.current.intensity, greenRing, 0.05)
    }
  })

  return (
    <>
      <ambientLight ref={ambientRef} intensity={0.5} color="#1E2638" />
      <hemisphereLight intensity={0.6} color="#38BDF8" groundColor="#0A0B0D" />
      
      <directionalLight 
        ref={mainLightRef} 
        position={[12, 24, 12]} 
        color="#F8FAFC"
        intensity={1.2} 
        castShadow 
      />

      <directionalLight 
        ref={rimLightRef} 
        position={[-15, 12, -15]} 
        color="#007CFF"
        intensity={2.0} 
      />

      {/* Point light illuminating the central green ring floor boundary */}
      <pointLight ref={greenRingLightRef} position={[0, 0.5, 0]} color="#39FF88" intensity={4.0} distance={14} />

      <pointLight ref={dangerLightRef} position={[6, 3, 0]} color="#FF4A4A" intensity={0} distance={15} />
      <pointLight ref={twinLightRef} position={[0, 10, 0]} color="#007CFF" intensity={2} distance={40} />
    </>
  )
}
