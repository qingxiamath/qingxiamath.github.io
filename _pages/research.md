---
title: Research
permalink: /research/
class: research
lede: Partial differential equations in complex geometry, on grids that never have to fit it.
description: >-
  Research of Qing Xia: lattice Green's functions, difference potentials and boundary algebraic
  equations for PDEs in complex geometry on regular grids.
---

{% comment %}
  The three figures and their captions are in _includes/research-figures.html.
{% endcomment %}

{% include research-figures.html %}

Simulations usually begin by fitting a mesh to the geometry, or by rounding the geometry to a grid. Both are costly exactly where the physics happens: at boundaries, interfaces and moving fronts. Our vision is one discrete framework in which the grid never has to fit the geometry. The discrete equations are handled exactly on an infinite regular lattice, the geometry enters only through the grid points beside it, and forward simulation, sensitivity and inversion share the same discrete structure across waves, flows, solids and surfaces.

## The idea

The key object is the lattice Green's function, the exact inverse of the discrete operator on the infinite lattice. With it, the discrete solution is determined by its values on a thin layer of grid points straddling the boundary, and a discrete Calderón projection characterizes exactly which boundary data are admissible. A problem in a complex or unbounded domain thus becomes a boundary algebraic equation posed on the grid itself: the discrete counterpart of a boundary integral equation, with no singular quadrature, no body-fitted mesh and no artificial truncation. The construction descends from Ryaben'kii's difference potentials.

So far we have developed it for interior, exterior and interface problems in two and three dimensions, for bulk–surface coupling, for evolving and implicitly defined geometries, for Stokes flow, and for acoustic and electromagnetic scattering, where outgoing radiation is built into the lattice instead of being absorbed by a layer. One application is active noise control. The same lattice extensions also stabilize cut-cell finite elements without penalty terms.

## Where we are heading

- **Theory.** Stability and error bounds that do not depend on how the geometry happens to cut the grid, so that the methods can be trusted without tuning.
- **Breadth.** One discrete structure for waves up to Maxwell's equations, for elastic solids and fluids, and for equations on surfaces, in forward and inverse problems alike.
- **Lattices in the physics.** Problems in which the lattice is part of the model rather than a numerical choice, so that exactness on the lattice changes conclusions, not just digits.

As AI makes code cheap to produce, we value computations whose errors can be bounded and checked, and predictions tested against measurements. We welcome contact from scientists and engineers with problems of this kind, and from students: <a href="/#contact" data-u="{{ site.author.email.user }}" data-d="{{ site.author.email.domain }}">email</a>.
