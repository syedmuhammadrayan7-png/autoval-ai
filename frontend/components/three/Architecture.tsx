"use client"

import { useEffect, useMemo } from "react"

import * as THREE from "three"
import { RectAreaLightUniformsLib } from "three/examples/jsm/lights/RectAreaLightUniformsLib.js"

function contactTexture() {
  const canvas = document.createElement("canvas")
  canvas.width = canvas.height = 128
  const ctx = canvas.getContext("2d")!

    const g = ctx.createRadialGradient(64,64,0,64,64,64)
    g.addColorStop(0,"rgba(0,0,0,.94)")
    g.addColorStop(.55,"rgba(0,0,0,.70)")
    g.addColorStop(.87,"rgba(0,0,0,.17)")
    g.addColorStop(1,"rgba(0,0,0,0)")
    ctx.fillStyle = g
    ctx.fillRect(0,0,128,128)
    return new THREE.CanvasTexture(canvas)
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

export function Architecture() {
  const contact = useMemo(() => {
    RectAreaLightUniformsLib.init()
    return contactTexture()
  }, [])
  useEffect(() => () => contact.dispose(), [contact])
  return <>
    <mesh rotation={[-Math.PI/2,0,0]} position={[0,.0007,.04]}>
      <planeGeometry args={[3.1,5.55]}/>
      <meshBasicMaterial map={contact} transparent depthWrite={false}/>
    </mesh>
    {[-.83,.83].map(x=>[-1.156,1.495].map(z=><mesh key={x+","+z} position={[x,.001,z]} rotation={[-Math.PI/2,0,0]}>
      <planeGeometry args={[.73,.92]}/><meshBasicMaterial map={contact} transparent opacity={.72} depthWrite={false}/>
    </mesh>))}
    <hemisphereLight args={["#f2dbcd","#251b1c",.24]}/>
    <directionalLight position={[-3.2,5.9,-3.1]} intensity={1.35} color="#ffefdf"
      />
    <Softbox at={[-3.1,3.4,-2.25]} target={[0,.49,-.45]} size={[4.1,.52]} tint="#fff8f1" power={2.5}/>
    <Softbox at={[2.35,2.81,1.45]} target={[0,.60,0]} size={[.65,5.3]} tint="#efdfd0" power={2.7}/>
    <Softbox at={[.45,2.61,-4.9]} target={[0,.48,0]} size={[4.7,.52]} tint="#dce5ee" power={1.55}/>
    <pointLight position={[3.6,.51,3.4]} color="#a12325" intensity={2.8} distance={8} decay={2}/>
  </>
}
