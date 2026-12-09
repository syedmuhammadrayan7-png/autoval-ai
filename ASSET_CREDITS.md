# Showroom asset credits

| Asset | Author and distribution | License | AutoVal AI adaptation |
| --- | --- | --- | --- |
| Ferrari 458 Italia, `frontend/public/models/458.glb` | vicent091036. [Original listing](https://sketchfab.com/models/57bf6cc56931426e87494f554df1dab6), [Three.js r180 distribution](https://github.com/mrdoob/three.js/blob/r180/examples/models/gltf/ferrari.glb), [upstream license record](https://github.com/mrdoob/three.js/issues/23089) | [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) | Preserved geometry and Draco compression. Reworked 17 PBR materials, including configurable clearcoat paint, glass alpha, rubber, trim, alloy wheels and emissive lights. Embedded creator and license attribution in the GLB. |
| Studio Small 09, `frontend/public/environments/studio.hdr` | Sergej Majboroda, [Poly Haven](https://polyhaven.com/a/studio_small_09) | [CC0 1.0](https://polyhaven.com/license) | Local 1024 × 512 Radiance HDR file for physically based environmental lighting. |
| Draco glTF decoder, `frontend/public/draco/` | Google Draco contributors. [Three.js r180 glTF decoder distribution](https://github.com/mrdoob/three.js/tree/r180/examples/jsm/libs/draco/gltf) | [Apache License 2.0](https://github.com/google/draco/blob/1.5.7/LICENSE) | Unmodified WebAssembly decoder, wrapper and JavaScript fallback. Full license included beside the files. |

The fallback photograph-style illustration in `frontend/public/images/showroom-poster.webp` is a local Chromium WebGL render of the credited 458 and HDRI. The circular studio geometry, polished floor, light arrangement and camera framing were created for this project. The render is an adaptation of the model under CC BY 4.0.

The showroom vehicle illustrates the valuation interface. The model's creator and the vehicle manufacturer have no stated affiliation with AutoVal AI. Paint and lighting are presentation controls.

The showroom uses the open-top geometry in the licensed model. Rosso Corsa-inspired body paint, wheel details, softbox lighting and the six camera compositions were adapted for AutoVal AI.
The Signature scene uses the same attributed 458 geometry with a red photographic backdrop, revised glass, black alloy wheels and narrower studio highlights. The earlier studio render remains available as the fallback poster.
