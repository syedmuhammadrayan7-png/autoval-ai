"use client"

import { Component, Suspense, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, type ReactNode } from "react"
import { Canvas, useFrame, useThree } from "@react-three/fiber"
import { Environment, OrbitControls, useProgress } from "@react-three/drei"
import * as THREE from "three"
import { Architecture } from "./Architecture"
import { Car } from "./Car"

import type {ScrollTimeline as Timeline} from './ScrollTimeline'
export interface ShowroomProps {
  timeline?: Timeline
  progress: number
  paint?: string
  interactive?: boolean
  resetKey?: number
}

const POSTER = "/images/showroom-poster.webp"
const DEFAULT_PAINT = "#c81016"
const BACKDROP = { position: "absolute" as const, inset: 0, background: `#140f10 url(${POSTER}) center / cover no-repeat` }
// Positions in metres; the model faces -Z. Lenses describe the horizontal
// field so narrow landing panels and mobile compositions frame the same subject.
const positions = [
  [-7.75,1.10,-.58], [-4.25,1.43,-5.65], [-6.9,1.13,-.24],
  [-2.76,.74,-1.64], [-6.55,2.20,4.25], [-2.22,1.33,6.30],
]
const targets = [
  [0,.66,0], [0,.59,-.08], [0,.56,.03],
  [-.83,.47,-1.10], [0,.64,.04], [0,.57,.32],
]
const horizontalFovs = [43,40,43,50,45,33]

function curve(points: number[][]) {
  return new THREE.CatmullRomCurve3(points.map(([x,y,z]) => new THREE.Vector3(x,y,z)), false, "catmullrom", 0.30)
}
const cameraPath = curve(positions)
const targetPath = curve(targets)

function sample(values: number[], t: number) {
  const x = t*(values.length-1)
  const i = Math.min(Math.floor(x),values.length-2)
  return THREE.MathUtils.lerp(values[i], values[i+1], THREE.MathUtils.smootherstep(x-i,0,1))
}

function CameraRig({ progress, interactive, resetKey, reduced, timeline }: {
  progress: number; interactive: boolean; resetKey: number; reduced: boolean; timeline?:Timeline
}) {
  const {get, size, invalidate} = useThree()
  const controls = useRef<React.ComponentRef<typeof OrbitControls>>(null)
  useLayoutEffect(() => {
    if (!size.width || !size.height) return
    const ratio = size.width/size.height
    const target=new THREE.Vector3(),position=new THREE.Vector3();
    const update=()=>{
    const camera=get().camera
    if (!(camera instanceof THREE.PerspectiveCamera)) return
    const t = reduced && !interactive ? 0 : (timeline?.value ?? progress)
    if(interactive)target.set(0,.60,0);else targetPath.getPoint(t,target)
    if(interactive)position.set(-4.5,1.5,-5.2);else cameraPath.getPoint(t,position)
    camera.position.copy(position)
    const layoutShift = !interactive && ratio > 1.15 ? THREE.MathUtils.smoothstep(t,0,.19) : 0
    const fieldScale = 1 + .52*layoutShift
    const horizontalFov = interactive ? 48 : sample(horizontalFovs,t)
    const verticalFov = 2*Math.atan(Math.tan(THREE.MathUtils.degToRad(horizontalFov / 2)) * fieldScale / ratio)
    camera.fov = THREE.MathUtils.clamp(THREE.MathUtils.radToDeg(verticalFov),interactive ? 14 : 15,78)
    camera.near = .06
    camera.far = 64
    camera.clearViewOffset()
    if(!interactive && ratio>1.15)camera.setViewOffset(size.width,size.height,-.165*size.width*layoutShift,0,size.width,size.height)
    camera.lookAt(target)
    camera.updateProjectionMatrix()
    if (controls.current) {
      controls.current.target.copy(target)
      controls.current.update()
    }
    invalidate()
    };update();timeline?.addEventListener("sample",update)
    return ()=>timeline?.removeEventListener("sample",update)
  }, [timeline,get,size.width,size.height,progress,interactive,resetKey,reduced,invalidate])
  return interactive ? <OrbitControls ref={controls} makeDefault enablePan={false}
    enableDamping dampingFactor={0.12} minDistance={3.2} maxDistance={8.8}
    minPolarAngle={0.32} maxPolarAngle={Math.PI*0.485} /> : null
}

function Ignition({ animate }: { animate: boolean }) {
  const start = useRef<number | null>(null)
  useFrame(({ gl, invalidate }) => {
    if (!animate) {
      gl.toneMappingExposure = 1.04
      return
    }
    const now = performance.now()
    start.current ??= now
    const gain = THREE.MathUtils.smoothstep(now-start.current,0,1350)
    gl.toneMappingExposure = THREE.MathUtils.lerp(0.18,1.04,gain)
    if (gain < 1) invalidate()
  })
  return null
}

function Loader() {
  const {progress} = useProgress()
  return <div role="status" style={{position:"absolute",bottom:"19%",right:"5%",font:"12px ui-monospace,monospace",color:"#e1e7ed",letterSpacing:".07em",background:"#13171bd9",padding:"7px 10px"}}>
    Loading showroom {Math.round(progress)}%
  </div>
}

function Ready({ onReady }: { onReady: () => void }) {
  useEffect(onReady,[onReady])
  return null
}

// Reveal only after the main scene (including its transparent objects) was drawn.
function FirstLandingFrame({onReady}:{onReady:()=>void}) {
  const {get, invalidate} = useThree()
  useLayoutEffect(() => {
    const scene = get().scene
    const previous = scene.onAfterRender
    let pending = true
    const afterRender: typeof previous = function (...args) {
      previous.apply(scene,args)
      if (pending && args[0].getRenderTarget() === null) {
        pending = false
        scene.onAfterRender = previous
        onReady()
      }
    }
    scene.onAfterRender = afterRender
    invalidate()
    return () => { if (scene.onAfterRender === afterRender) scene.onAfterRender = previous }
  }, [get,invalidate,onReady])
  return null
}

class SceneBoundary extends Component<{ children: ReactNode; onFailure: () => void }, { failed: boolean }> {
  state = { failed: false }
  static getDerivedStateFromError() { return { failed: true } }
  componentDidCatch() { this.props.onFailure() }
  render() { return this.state.failed ? null : this.props.children }
}

export function Showroom({ progress, timeline, paint = DEFAULT_PAINT, interactive = false, resetKey = 0 }: ShowroomProps) {
  const host = useRef<HTMLDivElement>(null)
  const [visible, setVisible] = useState(false)
  const [entered, setEntered] = useState(false)
  const [ready, setReady] = useState(false)
  const [failed, setFailed] = useState(false)
  const [reduced, setReduced] = useState(false)
  const [low] = useState(() => typeof window !== "undefined" && (navigator.hardwareConcurrency <= 4 || window.matchMedia("(max-width: 700px)").matches))
  const reportReady = useCallback(() => setReady(true),[])
  const reportFailure = useCallback(() => setFailed(true),[])
  useEffect(() => {
    const pref = window.matchMedia("(prefers-reduced-motion: reduce)")
    const sync = () => setReduced(pref.matches)
    sync()

    pref.addEventListener("change",sync)
    const observer = new IntersectionObserver(([entry]) => {
      setVisible(entry.isIntersecting)
      if (entry.isIntersecting) setEntered(true)
    }, { rootMargin: "100px" })
    if (host.current) observer.observe(host.current)
    return () => { observer.disconnect(); pref.removeEventListener("change",sync) }
  }, [])
  const t = THREE.MathUtils.clamp(Number.isFinite(progress) ? progress : 0,0,1)

  const glOptions = useMemo(() => ({antialias:true, alpha:true, powerPreference:"high-performance" as const, toneMapping:THREE.ACESFilmicToneMapping, toneMappingExposure:1.04}),[])
  return <div ref={host} aria-label={interactive ? "Interactive sports car showroom. Drag to orbit and scroll to zoom." : "Rosso Corsa Ferrari 458 in a warm-lit obsidian gallery"}
    style={{...BACKDROP, background:interactive ? (ready&&!failed ? "radial-gradient(ellipse at 50% 56%,#504047,#171519 68%)" : BACKDROP.background) : (failed ? "url(/images/signature-fallback.webp) center / 76% auto no-repeat" : "transparent"), overflow:"hidden", isolation:"isolate"}}>
    {entered && !failed && <SceneBoundary onFailure={reportFailure}>
      <Canvas shadows={false} dpr={[1,low ? 1 : 1.35]} frameloop={visible ? "demand" : "never"}
        gl={glOptions} camera={{fov:34,near:0.08,far:85,position:interactive ? [-1.4,1.04,-6.75] : [-7.75,1.10,-.58]}}
        fallback="Your browser cannot display the interactive 3D showroom."
        onCreated={({gl}) => { gl.domElement.addEventListener("webglcontextlost", reportFailure, {once:true}) }}
        style={{position:"absolute",inset:0,opacity:ready ? 1 : 0,transition: reduced ? undefined : "opacity 350ms ease-out",touchAction:interactive ? "none" : "pan-y"}}>
        <Suspense fallback={null}>
          <Environment files="/environments/studio.hdr" environmentIntensity={0.43} environmentRotation={[0,0.89,0]} />
          <Architecture/>
          <group><Car timeline={reduced ? undefined : timeline} paint={paint} progress={interactive || reduced ? 0.7 : t} /></group>
          <CameraRig timeline={timeline} interactive={interactive} progress={interactive ? 0 : t} resetKey={resetKey} reduced={reduced}/>
          <Ignition animate={!reduced && !interactive}/>
          {interactive ? <Ready onReady={reportReady}/> : <FirstLandingFrame onReady={reportReady}/>}
        </Suspense>
      </Canvas>
    </SceneBoundary>}
    {entered && !ready && !failed && (interactive ? <Loader/> : <span className="signatureLoading" role="status">Preparing showroom</span>)}
    {failed && <span role="status" style={{position:"absolute",bottom:"12%",right:"4%",padding:"6px 8px",font:"12px ui-monospace,monospace",background:"#121518c9",color:"white"}}>Showroom still · 3D unavailable</span>}
  </div>
}

export default Showroom





