# AeroTwin Turbine Blade Viewer (React)

A 3D viewer for a jet-engine turbine blade, built for the AeroTwin digital twin project.

## Features
- Turbine blade generated in code from stacked airfoil cross-sections that narrow and twist towards the tip
- Mouse rotation and zoom, front/side/top camera views and auto-rotation
- Temperature heat map from blue (300 K) to red (900 K) with a colour legend
- Time-series playback: play button and slider over a 10-second window
- Toggle to show random collocation points on the blade surface
- Dashboard with Viewer and Charts tabs, and a PINN vs CFD time chart

## Data
The temperatures are mock data from a heat-diffusion function (`temperature` in `src/JetBlade.jsx`).
Replace this function with the PINN predictions when they are ready.
The chart values in `src/Charts.jsx` are illustrative until real timings are added.

## Tech
React, Vite, Three.js, React Three Fiber

## Run
npm install
npm run dev