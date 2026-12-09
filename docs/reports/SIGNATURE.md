# Signature showroom verification

The working pre-refinement checkpoint is c5f3102. The screenshots before-signature.png and before-configurator.png were copied from that version. The six chapter screenshots, mobile view, configurator.png, configurator-rotated.png and configurator-blue.png show the revised production application.

## Scroll measurement

Chrome ran a 90-step scroll on the local Intel UHD Graphics D3D11 renderer at 1366 by 768. The harness measures animation-frame intervals and WebGL draw invocations after warm-up. RequestAnimationFrame cadence is a browser timing measurement and does not certify physical display presentation.

| Measure | Baseline | Final, three runs |
| --- | --- | --- |
| Average animation ticks per second | 53.9 | 74.2, 96.4, 69.1 |
| Median interval, ms | 20.8 | 13.8, 7.2, 13.9 |
| 95th percentile interval, ms | 21.0 | 27.8, 14.0, 20.9 |
| Draw calls per sampled tick | 189.8 | 57.7 on each run |

The previous planar reflection rendered a second vehicle view, and shadow maps added work for a stationary car. The revised scene uses contact shadows, environmental material reflections and a transparent canvas over a photographic gradient. Scroll samples update the camera and lamp materials directly. React updates the displayed chapter at section boundaries. The camera reuses vectors and the canvas renders on demand. Repeat measurement from frontend with node profile-showroom.mjs.

Chrome exercised all six chapters, reverse scrolling, desktop and mobile composition, reduced-motion navigation, and disabled-WebGL fallback. Configurator captures cover default angle, drag rotation and cosmetic paint. The workflow passed registration, login, inference, history, saved vehicle CRUD, authenticated metrics, API failure retry, logout, and admin reload. ESLint, TypeScript, production build and four backend tests passed. Test activity used local QA accounts. The only new attachment accessible in this turn was the written brief.
