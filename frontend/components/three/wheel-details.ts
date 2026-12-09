"use client"

import * as THREE from "three"

const WHEELS = [
  [-.861,.3574,-1.1538,.2156],[.8463,.3600,-1.1546,.2156],
  [-.8542,.3574,1.4962,.2026],[.8486,.3574,1.4952,.2026]
]

function rotorMap() {
  const canvas = document.createElement("canvas")
  canvas.width = canvas.height = 256
  const ctx = canvas.getContext("2d")!
  ctx.fillStyle = "#7b7773"
  ctx.fillRect(0,0,256,256)
  ctx.translate(128,128)
  for (let r=52; r<=127; r++) {
    const shade = Math.round(105 + 18*Math.sin(r*1.1) + 8*Math.cos(r*2.7))
    ctx.strokeStyle = `rgb(${shade},${shade-1},${shade-3})`
    ctx.lineWidth = 1
    ctx.beginPath(); ctx.arc(0,0,r,0,Math.PI*2); ctx.stroke()
  }
  for (let group=0; group<18; group++) {
    for (let hole=0; hole<4; hole++) {
      const t = group*Math.PI/9 + hole*.045
      const radius = 72 + hole*14
      const x = radius*Math.cos(t), y = radius*Math.sin(t)
      ctx.fillStyle = "#aeaaa1"; ctx.beginPath(); ctx.arc(x,y+.67,2.6,0,Math.PI*2); ctx.fill()
      ctx.fillStyle = "#302f2f"; ctx.beginPath(); ctx.arc(x,y,2.28,0,Math.PI*2); ctx.fill()
    }
  }
  const map = new THREE.CanvasTexture(canvas)
  map.colorSpace = THREE.SRGBColorSpace
  return map
}

// The source has no UVs. Project the disk finish in axle space to retain the
// source's machined geometry through close-up and orbit shots.
export function fitWheelDetails(instance: THREE.Object3D) {
  const map = rotorMap()
  const disc = new THREE.MeshStandardMaterial({map,metalness:.66,roughness:.41})
  const caliper = new THREE.MeshStandardMaterial({color:"#782d24",metalness:.38,roughness:.34})
  const caliperShape = new THREE.Shape()
  caliperShape.moveTo(-.027,-.088)
  caliperShape.quadraticCurveTo(.003,-.099,.022,-.058)
  caliperShape.quadraticCurveTo(.044,0,.021,.063)
  caliperShape.quadraticCurveTo(.004,.098,-.034,.077)
  caliperShape.lineTo(-.050,.050)
  caliperShape.quadraticCurveTo(-.030,0,-.045,-.048)
  caliperShape.closePath()
  const casting = new THREE.ExtrudeGeometry(caliperShape,{depth:.039,bevelEnabled:true,bevelSegments:3,bevelSize:.006,bevelThickness:.006,steps:1,curveSegments:12})
  const diskGeometries: THREE.BufferGeometry[] = []
  instance.updateMatrixWorld(true)
  instance.traverse(node => {
    if (!(node instanceof THREE.Mesh) || !/^brake(?:_?\d+)?$/.test(node.name)) return
    const hub = node.getWorldPosition(new THREE.Vector3())
    const item = WHEELS.find(([x,,z])=>Math.sign(x)===Math.sign(hub.x) && Math.sign(z)===Math.sign(hub.z))
    if (!item) return
    const [,y,z,radius]=item, point = new THREE.Vector3()
    const geometry = node.geometry.clone()
    const positions = geometry.getAttribute("position")
    const uv = new Float32Array(positions.count * 2)
    for(let i=0; i<positions.count; i++) {
      point.fromBufferAttribute(positions,i).applyMatrix4(node.matrixWorld)
      uv[2*i] = .5 + (point.z-z)/(2*radius)
      uv[2*i+1] = .5 + (point.y-y)/(2*radius)
    }
    geometry.setAttribute("uv",new THREE.BufferAttribute(uv,2))
    node.geometry = geometry
    node.material = disc
    diskGeometries.push(geometry)
  })
  for (const [x,y,z,radius] of WHEELS) {
    const mesh = new THREE.Mesh(casting,caliper)
    mesh.position.set(x + Math.sign(x)*.003,y+.025,z+radius*.81)
    mesh.rotation.y = Math.sign(x)*Math.PI/2
    mesh.castShadow = true
    instance.add(mesh)
  }
  return () => {
    map.dispose(); disc.dispose(); caliper.dispose(); casting.dispose()
    diskGeometries.forEach(geometry=>geometry.dispose())
  }
}
