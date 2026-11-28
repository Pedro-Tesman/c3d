C3D Engine — README (English)

An interactive 3D renderer written in pure Python for the Computer Graphics course at UFSC (2026.1).

What it is

A from-scratch 3D engine: no OpenGL, no DirectX, no rendering libraries — just Python and a Tkinter Canvas acting as the “screen”. The entire pipeline is implemented manually in software: transformations, camera, clipping, rasterization, z-buffer, and lighting.

The project renders:

    3D points, lines, and polygons (scanline fill and depth testing via z-buffer);

    Cubic Bézier and B-Spline curves (evaluated through the geometric matrix and forward differences);

    Bicubic surfaces (Bézier and B-Spline), with automatic subdivision of control meshes larger than 4×4 into patches using a sliding window;

    Phong lighting (ambient, diffuse, and specular) with a material/shader list.

It also includes a full interface: object selection by clicking, a properties panel (position/rotation/scale), object list, creation windows, transformation queue, mouse panning/orbit/zoom, and .obj import/export (with custom extensions for surfaces).

Context

The course assignment was split into two parts:

    Mandatory part — the full functional system: 3D visualization pipeline, camera, clipping (Cohen–Sutherland and Liang–Barsky for lines; Sutherland–Hodgman for polygons), z-buffered rasterization, curve/surface modeling, and an interactive UI.

    Optional part — software raytracing. We chose to implement it, so in addition to the classic rasterized pipeline the engine also supports ray-traced rendering.

Important warning

Because it is 100% software in Python — which was a requirement of the assignment — performance is… limited. A weak machine will probably not run even the simplest polygons at interactive rates. Every pixel is computed in pure Python, and every frame redraws the whole framebuffer (including the z-buffer). Keep that in mind before running it on an old laptop.
Stack

    Python 3 (pure, no rendering dependencies)

    Tkinter (UI and canvas)

    Pillow (only to convert the framebuffer into an image on the canvas)

    math and re for everything else

No GPU is used. No hardware shaders. Just for loops and linear algebra.
Note on language

The source code — identifiers, comments, UI strings, and documentation — is almost entirely written in Portuguese, following the convention of the course project.
