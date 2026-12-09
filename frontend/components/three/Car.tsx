"use client"

import { useEffect, useLayoutEffect, useMemo } from "react"
import { useGLTF } from "@react-three/drei"
import * as THREE from "three"
import { fitWheelDetails } from "./wheel-details"

const MODEL = "/models/458.glb"
const HEADLIGHT = /^(lights|leds|Projector_Glass|Turn_Signal_LED)$/i
const TAILLIGHT = /^(lights_red|brakes|Taillight_Glass)$/i

function Headlamp({ side, intensity }: { side: number; intensity: number }) {
  const target = useMemo(() => new THREE.Object3D(), [])
  return <>
    <primitive object={target} position={[side*0.87,-0.24,-5.8]} />
    <spotLight position={[side*0.68,0.60,-1.845]} target={target} color="#e4eeff"
      intensity={intensity} distance={8} angle={0.24} penumbra={0.7} />
  </>
}

export function Car({ paint, progress, timeline }: { paint: string; progress: number; timeline?: import("./ScrollTimeline").ScrollTimeline }) {
  const { scene } = useGLTF(MODEL, "/draco/")
  const { instance, finishes, headlamps, taillamps, releaseWheels } = useMemo(() => {
    const instance = scene.clone(true)
    const finishes: THREE.MeshStandardMaterial[] = []
    const headlamps: THREE.MeshStandardMaterial[] = []
    const taillamps: THREE.MeshStandardMaterial[] = []
    const clones = new Map<string, THREE.Material>()
    instance.traverse(node => {
      if (!(node instanceof THREE.Mesh)) return
      const original = Array.isArray(node.material) ? node.material : [node.material]
      const materials = original.map((source: THREE.Material) => {
        const key = source.uuid + (/^(rim_|wheel)/i.test(node.name) ? "-rim" : "")
        let material = clones.get(key)
        if (!material) {
          material = source.clone()
          clones.set(key, material)
        }
        if (material instanceof THREE.MeshStandardMaterial) {
          if (/^(rim_|wheel)/i.test(node.name)) {material.color.set("#191a1c");material.metalness=.78;material.roughness=.31}
          if (node.name==="glass") {material.color.set("#29343b");material.transparent=true;material.opacity=.43;material.roughness=.09}
          if ([node.name, material.name].some(name => /^body(?:_color)?$/i.test(name))) finishes.push(material)
          if ([node.name, material.name].some(name => HEADLIGHT.test(name))) headlamps.push(material)
          if ([node.name, material.name].some(name => TAILLIGHT.test(name))) taillamps.push(material)
        }
        return material
      })
      node.material = Array.isArray(node.material) ? materials : materials[0]
      node.castShadow = node.name !== "glass"
      if (node.name === "glass" && node.material instanceof THREE.Material) node.material.depthWrite = false
      node.receiveShadow = true
    })
    const releaseWheels = fitWheelDetails(instance)
    return { instance, finishes, headlamps, taillamps, releaseWheels }
  }, [scene])
  useLayoutEffect(() => {
    finishes.forEach(material => {
      material.color.set(paint)
      const color = new THREE.Color(paint)
      const pigmented = color.r > 1.6*color.g && color.r > 1.6*color.b
      material.metalness = pigmented ? .18 : .53
      material.roughness = .23
      if (material instanceof THREE.MeshPhysicalMaterial) {
        material.clearcoat = 1
        material.clearcoatRoughness = .11
        material.ior = 1.5
      }
    })
  }, [finishes, paint])
  useLayoutEffect(() => {
    const update=()=>{
    const t=timeline?.value ?? progress
    const ignition = THREE.MathUtils.smoothstep(t, 0, 0.12)
    headlamps.forEach(material => {
      material.emissive.set("#edf3ff")
      material.emissiveIntensity = 1.1 + 2.4 * ignition
    })
    taillamps.forEach(material => {
      material.emissive.set("#e90708")
      material.emissiveIntensity = 0.12 + .88 * THREE.MathUtils.smoothstep(t, 0.6, 0.81)
    })
    };update();timeline?.addEventListener("sample",update);return ()=>timeline?.removeEventListener("sample",update)
  }, [headlamps, taillamps, progress,timeline])
  useEffect(() => () => {
    releaseWheels()
    const used = new Set<THREE.Material>()
    instance.traverse(node => {
      if (node instanceof THREE.Mesh) {
        for (const m of Array.isArray(node.material) ? node.material : [node.material]) used.add(m)
      }
    })
    used.forEach(m => m.dispose())
  }, [instance, releaseWheels])
  const beam = 1.5 + 17 * THREE.MathUtils.smoothstep(progress,0,0.12)
  return <>
    <primitive object={instance} dispose={null} />
    <Headlamp side={-1} intensity={beam} /><Headlamp side={1} intensity={beam} />
  </>
}

