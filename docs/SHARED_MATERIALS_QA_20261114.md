# Shared materials QA candidates

Build the default Form in its canonical working slot with the Component Factory.
For a separate lit string-light candidate, use the Form's lit profile slot and
pass the optional offline preset:

```powershell
python tools/component_factory/workflow.py build --run work-076bec0dd6162d7df27d --family string_lights --form wall_drape --material-preset string_lights_lit
```

The request and item metadata record the preset. The native Form parameters and
the default unlit build have the same contract. The preset changes the bulb
material and exports visible emission. It does not export scene lights or require
changes to the browser renderer.

The exporter retains authored metre UVs. Automatic wrap is conservative: it
recognizes closed, coaxial rings in local Z on uniformly scaled ceramic islands,
uses a whole number of tiles around the circumference, and leaves plane caps
on box projection. Rings along a nonlocal axis or incomplete surfaces fall back
to the existing projection. A material shared by any mesh lacking authored UVs
uses isotropic exported specular, even when some users have authored UVs, so it
cannot accidentally inherit a discontinuous brushed direction.

Ready assets are immutable. New shared-material builds are separate QA
candidates and need independent exact-SHA visual review.
