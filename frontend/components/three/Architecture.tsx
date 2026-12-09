"use client"

import { useEffect, useMemo } from "react"
import { MeshReflectorMaterial } from "@react-three/drei"
import * as THREE from "three"
import { RectAreaLightUniformsLib } from "three/examples/jsm/lights/RectAreaLightUniformsLib.js"

const WALL_RADIUS = 10
const PANELS = [-2.50, -1.08, 0.12, 1.47, 2.75]
const FLOOR_SIZE = 58

function surfaceTexture(shadow: boolean) {
  const canvas = document.createElement("canvas")
  canvas.width = canvas.height = shadow ? 128 : 256
  const ctx = canvas.getContext("2d")!
  if (shadow) {
    const g = ctx.createRadialGradient(64,64,0,64,64,64)
    g.addColorStop(0,"rgba(0,0,0,.94)")
    g.addColorStop(.55,"rgba(0,0,0,.70)")
    g.addColorStop(.87,"rgba(0,0,0,.17)")
    g.addColorStop(1,"rgba(0,0,0,0)")
    ctx.fillStyle = g
    ctx.fillRect(0,0,128,128)
    return new THREE.CanvasTexture(canvas)
  }
  const image = ctx.createImageData(256,256)
  let seed = 1972
  for (let i = 0; i < image.data.length; i += 4) {
    seed = (1664525 * seed + 1013904223) >>> 0
    const value = 166 + (seed >>> 27)
    image.data.set([value,value,value,255],i)
  }
  ctx.putImageData(image,0,0)
  const grain = new THREE.CanvasTexture(canvas)
  grain.wrapS = grain.wrapT = THREE.RepeatWrapping
  grain.repeat.set(30,30)
  grain.anisotropy = 4
  return grain
}

function Cove({ radius, height, width, color }: {radius:number; height:number; width:number; color:string}) {
  return <mesh position={[0,height,0]}>
    <cylinderGeometry args={[radius,radius,width,128,1,true]}/>
    <meshBasicMaterial color={color} side={THREE.BackSide}/>
  </mesh>
}

function Softbox({ at, target, size, tint, power }: {
  at: [number,number,number]; target: [number,number,number]; size: [number,number]; tint:string; power:number
}) {
  const rotation = new THREE.Object3D()
  rotation.position.set(...at)
  rotation.lookAt(...target)
  rotation.rotateY(Math.PI)
  return <rectAreaLight position={at} quaternion={rotation.quaternion} color={tint} intensity={power} width={size[0]} height={size[1]}/>
}

export function Architecture({ progress, low }: { progress: number; low: boolean }) {
  const surfaces = useMemo(() => {
    RectAreaLightUniformsLib.init()
    return {grain:surfaceTexture(false), contact:surfaceTexture(true)}
  }, [])
  useEffect(() => () => {surfaces.grain.dispose(); surfaces.contact.dispose()}, [surfaces])
  const lift = THREE.MathUtils.smoothstep(progress,0,.23)
  return <>
    <color attach="background" args={["#120e0f"]}/>
    <fogExp2 attach="fog" args={["#181112",.012]}/>
    {/* A circular gallery surrounds the vehicle at every camera angle. */}
    <mesh position={[0,3.75,0]}>
      <cylinderGeometry args={[WALL_RADIUS,WALL_RADIUS,7.56,128,1,true]}/>
      <meshStandardMaterial color="#2d211f" side={THREE.BackSide} roughness={.73} metalness={.26} envMapIntensity={.21}/>
    </mesh>
    {PANELS.map((angle,i) => <group key={angle} rotation={[0,angle,0]}>
      <mesh position={[0,3.8,0]}>
        <cylinderGeometry args={[9.90,9.90,7.3,40,1,true,0,.77]}/>
        <meshStandardMaterial color={i%2===0?"#2c2421":"#271e21"} side={THREE.BackSide} roughness={.55} metalness={.54} envMapIntensity={.48}/>
      </mesh>
      <mesh position={[0,2.53,9.875]}>
        <boxGeometry args={[.030,4.82,.035]}/><meshBasicMaterial color="#c8a987"/>
      </mesh>
      <mesh position={[.067,2.53,9.892]}>
        <boxGeometry args={[.024,4.82,.018]}/><meshStandardMaterial color="#584437" roughness={.35} metalness={.68}/>
      </mesh>
    </group>)}
    <Cove radius={9.87} height={.19} width={.024} color="#90795f"/>
    <Cove radius={9.88} height={.125} width={.016} color="#482d26"/>
    <mesh position={[0,5.24,0]}><boxGeometry args={[7.2,.028,3.8]}/><meshBasicMaterial color="#ead9c7"/></mesh>
    <mesh rotation={[-Math.PI/2,0,0]} position={[0,-.011,0]} receiveShadow>
      <planeGeometry args={[FLOOR_SIZE,FLOOR_SIZE]}/>
      {low ? <meshStandardMaterial color="#251f20" metalness={.05} roughness={.69} bumpMap={surfaces.grain} bumpScale={.002} envMapIntensity={.09}/> :
        <MeshReflectorMaterial color="#261f20" metalness={.11} roughness={.67} bumpMap={surfaces.grain} bumpScale={.002} envMapIntensity={.10}
          resolution={512} blur={[160,100]} mixBlur={1} mixStrength={.71} mirror={.15}/>}
    </mesh>
    <mesh position={[0,-.006,0]} rotation={[-Math.PI/2,0,0]}>
      <ringGeometry args={[3.94,3.953,192]}/>
      <meshStandardMaterial color="#71594a" metalness={.68} roughness={.39}/>
    </mesh>
    <mesh rotation={[-Math.PI/2,0,0]} position={[0,.0007,.04]}>
      <planeGeometry args={[3.1,5.55]}/>
      <meshBasicMaterial map={surfaces.contact} transparent depthWrite={false}/>
    </mesh>
    {[-.83,.83].map(x=>[-1.156,1.495].map(z=><mesh key={x+","+z} position={[x,.001,z]} rotation={[-Math.PI/2,0,0]}>
      <planeGeometry args={[.73,.92]}/><meshBasicMaterial map={surfaces.contact} transparent opacity={.72} depthWrite={false}/>
    </mesh>))}
    <hemisphereLight args={["#f2dbcd","#251b1c",.24]}/>
    <directionalLight position={[-3.2,5.9,-3.1]} intensity={1.35} color="#ffefdf"
      castShadow={!low} shadow-mapSize={[1024,1024]} shadow-camera-left={-3.2} shadow-camera-right={3.2} shadow-camera-bottom={-3.2} shadow-camera-top={3.2}
      shadow-normalBias={.015} shadow-bias={-.00012} shadow-radius={3}/>
    <Softbox at={[-3.1,3.4,-2.25]} target={[0,.49,-.45]} size={[3.9,1.6]} tint="#fff8f1" power={2.4 + lift*.6}/>
    <Softbox at={[2.35,2.81,1.45]} target={[0,.60,0]} size={[1.45,5.3]} tint="#efdfd0" power={2.7}/>
    <Softbox at={[.45,2.61,-4.9]} target={[0,.48,0]} size={[4.7,.52]} tint="#dce5ee" power={1.55}/>
    <pointLight position={[3.6,.51,3.4]} color="#a12325" intensity={2.8} distance={8} decay={2}/>
  </>
}
