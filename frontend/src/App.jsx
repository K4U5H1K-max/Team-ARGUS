import { useEffect } from 'react'
import Lenis from 'lenis'
import { Canvas } from '@react-three/fiber'
import { useStore } from './store/useStore'
import Overlay from './components/dom/Overlay'
import MissionControl from './components/dom/MissionControl'
import Login from './components/dom/Login'
import SceneContainer from './components/webgl/SceneContainer'

export default function App() {
  const setProgress = useStore((state) => state.setProgress)
  const view = useStore((state) => state.view)
  const isAuthenticated = useStore((state) => state.isAuthenticated)

  useEffect(() => {
    const lenis = new Lenis({
      duration: 0.8,
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      direction: 'vertical',
      gestureDirection: 'vertical',
      smooth: true,
      mouseMultiplier: 1.6,
      smoothTouch: false,
      touchMultiplier: 2,
      infinite: false,
    })

    lenis.on('scroll', (e) => {
      setProgress(e.progress)
    })

    function raf(time) {
      lenis.raf(time)
      requestAnimationFrame(raf)
    }

    requestAnimationFrame(raf)

    return () => {
      lenis.destroy()
    }
  }, [setProgress])

  return (
    <>
      <div style={{ position: 'fixed', top: 0, left: 0, width: '100%', height: '100%', zIndex: 0 }}>
        <Canvas 
          camera={{ position: [0, 5, 20], fov: 45 }}
          gl={{ antialias: true, alpha: false, powerPreference: "high-performance" }}
          dpr={[1, 2]}
        >
          <color attach="background" args={['#0A0B0D']} />
          <SceneContainer />
        </Canvas>
      </div>
      
      {view === 'briefing' ? (
        /* Scrollable area to drive progress. 1300vh gives ~12-14 scrolls */
        <div style={{ height: '1300vh', position: 'relative', zIndex: 1 }}>
          <Overlay />
        </div>
      ) : (
        /* If not logged in, Mission Control cannot be accessed */
        isAuthenticated ? (
          <MissionControl />
        ) : (
          <Login />
        )
      )}
    </>
  )
}
