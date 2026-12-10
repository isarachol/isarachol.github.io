"""Build web-sized copies of the portfolio images into assets/img/.

Originals are never modified. Each output is resized so its longest side is at
most MAX_SIDE pixels, rotated upright, and saved without metadata (EXIF, GPS).

Usage:
    pip install pillow
    python tools/build_images.py [path/to/portfolio_folder]

The default source folder is ~/Documents/portfolio.
"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

MAX_SIDE = 1600
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img"
SRC = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.home() / "Documents" / "portfolio"

P = "portfolio_images"   # read from SRC (your original photos, never modified)
X = "extra_from_site"    # kept inside this repo: images saved from the old Google Site and GitHub READMEs

# output name -> source path (relative to SRC), or (source path, crop box).
# A crop box is (left, top, right, bottom) as fractions of the original, e.g. (0, 0.1, 1, 1) trims the top 10%.
# .jpg outputs are photos; .png outputs are diagrams, plots and screenshots that stay sharp as PNG.
IMAGES = {
    # About / personal
    "about/portrait.jpg": f"{P}/activities/camping/DSC08489.JPG",
    "about/camping.jpg": f"{P}/activities/camping/DSC08527.JPG",
    "about/climbing.jpg": f"{P}/activities/climbing/2023-04-divisional_276.jpg",
    "about/photo-helsinki.jpg": f"{P}/activities/photography/2022-06-HelsinkiCollection_29.jpg",
    "about/photo-harriman.jpg": f"{P}/activities/photography/2022-04-Harriman_2.jpg",

    # Research: soft robot design optimization (BU SRC Lab)
    "research/src-teaser.jpg": f"{P}/research_bu/teaser_RR.jpg",
    "research/src-upright.jpg": f"{P}/research_bu/S__15597577.jpg",
    "research/src-geometry.jpg": f"{P}/research_bu/3d_limb_v5.jpg",
    "research/src-fabrication.png": f"{P}/research_bu/manufacturing_diagram_v4.png",
    "research/src-buckling-test.jpg": f"{P}/research_bu/buckling_test_v5.png",
    "research/src-buckling-plot.jpg": f"{P}/research_bu/plot_buck_v6.jpg",
    "research/src-force-test.png": f"{P}/research_bu/force_test_v4.png",
    "research/src-force-plot-v7.jpg": f"{P}/research_bu/plot_force_v7.jpg",

    # Research: continuum robots (Stevens ARMs Lab)
    "research/arms-continuum-cad.png": f"{X}/arms/01.png",
    "research/arms-loadcell-wiring.png": f"{X}/arms/02.png",
    "research/arms-loadcell-rig.jpg": f"{X}/arms/03.jpg",
    "research/arms-cystoscope-cad.png": f"{X}/arms/05.png",
    "research/arms-cystoscope-servos.jpg": f"{X}/arms/06.jpg",
    "research/arms-aruco.png": f"{X}/arms/07.png",

    # Graduate projects (BU)
    "projects/walker.jpg": f"{P}/projects_bu/walking_robot/auto walking.jpg",
    "projects/walker-wiring.png": f"{X}/walker-wiring.png",
    "projects/5dof-frames.png": f"{P}/projects_bu/5dof/transforms_edited.png",
    "projects/5dof-sim.png": f"{P}/projects_bu/5dof/5dof.png",
    "projects/needle-device.jpg": f"{P}/projects_bu/imu_surgical/medical.jpg",
    "projects/sleeve-schematic.png": f"{X}/sleeve-schematic.png",
    "projects/sleeve-test.jpg": f"{P}/projects_bu/haptic_sleeve/S__10289195.jpg",
    "projects/sleeve-card.jpg": (f"{P}/projects_bu/haptic_sleeve/S__10289195.jpg", (0.28, 0, 0.88, 1)),
    "projects/qat-ground-truth.png": f"{P}/projects_bu/depthanything/ground-truth.png",
    "projects/qat-quantized.png": f"{P}/projects_bu/depthanything/quantized-1.png",
    "projects/formation-python.png": f"{X}/formation-python.png",
    "projects/formation-gazebo.png": f"{P}/projects_bu/multiagent/pathplan.png",
    "projects/fbod-svm.jpg": f"{P}/projects_bu/outlier_detection/ml.jpg",

    # Undergraduate projects (Stevens)
    "projects/esbr-design.png": f"{P}/projects_sit/senior_design/Final ESBR design.png",
    "projects/esbr-sketch.jpg": f"{P}/projects_sit/senior_design/Tan_first_design.jpg",
    "projects/esbr-fea.jpg": f"{P}/projects_sit/senior_design/shell SW.jpg",
    "projects/esbr-springs.jpg": f"{P}/projects_sit/senior_design/779743.jpg",
    "projects/esbr-lathe.jpg": f"{P}/projects_sit/senior_design/779671.jpg",
    "projects/esbr-actuator.jpg": f"{P}/projects_sit/senior_design/Control.jpg",
    "projects/pathplan-arena.png": f"{P}/projects_sit/robotics/arena_project.png",
    "projects/pathplan-stateflow.png": f"{P}/projects_sit/robotics/state_flow.png",
    "projects/pathplan-sim.png": f"{P}/projects_sit/robotics/navigating.png",
    "projects/petfeeder-circuit.jpg": f"{P}/projects_sit/mechatronics/20230508_141348.jpg",
    "projects/petfeeder-catapult.jpg": f"{P}/projects_sit/mechatronics/20230508_114838.mp4_000002437.png",
    "projects/baja-race.jpg": f"{P}/projects_sit/baja/DSC05312.JPG",
    "projects/baja-repair.jpg": f"{P}/projects_sit/baja/DSC04892.JPG",
    "projects/baja-team.jpg": f"{P}/projects_sit/baja/DSC05361.JPG",

    # Self-directed
    "projects/fidget-light.jpg": f"{P}/project_fun/gift/Screenshot 2026-03-29 020552.png",
    "projects/fidget-section.png": f"{P}/project_fun/gift/Screenshot 2026-03-29 021252.png",
    "projects/fidget-inside.jpg": f"{P}/project_fun/gift/Fig 1.JPG",
    "projects/fidget-switch.jpg": f"{P}/project_fun/gift/Fig 2.JPG",

    # Self-directed: DC motor characterization rig
    "projects/motor-rig.jpg": (f"{P}/project_fun/motor_test/Fig 4.jpg", (0, 0.03, 1, 1)),
    "projects/motor-card.jpg": (f"{P}/project_fun/motor_test/top2.jpg", (0, 0.48, 1, 0.949)),
    "projects/motor-fixture.jpg": f"{P}/project_fun/motor_test/top2.jpg",

    # Self-directed: ETH Zurich ROS 2 course (screenshots)
    "projects/ros-urdf-rviz.png": f"{P}/project_fun/ros_eth/image11.png",
    "projects/ros-gazebo-world.png": (f"{P}/project_fun/ros_eth/image15.png", (0.184, 0.046, 0.804, 0.947)),
    "projects/ros-rrt-rviz.png": (f"{P}/project_fun/ros_eth/image21.png", (0.307, 0.110, 0.729, 0.865)),
}


def source_path(rel: str) -> Path:
    return (ROOT if rel.startswith(X + "/") else SRC) / rel


def split(entry):
    """Return (source path, crop box or None) for an IMAGES value."""
    return entry if isinstance(entry, tuple) else (entry, None)


# Outputs whose source is blurry (e.g. an upscaled screenshot): apply an unsharp mask.
SHARPEN = {"projects/5dof-frames.png"}


def build(name: str, entry) -> None:
    rel, box = split(entry)
    src, dst = source_path(rel), OUT / name
    dst.parent.mkdir(parents=True, exist_ok=True)
    im = ImageOps.exif_transpose(Image.open(src))
    if box:
        w, h = im.size
        im = im.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)))
    if name in SHARPEN:
        im = im.filter(ImageFilter.UnsharpMask(radius=4, percent=300, threshold=1))
    im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    if dst.suffix == ".jpg":
        if im.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", im.size, "white")
            bg.paste(im.convert("RGBA"), mask=im.convert("RGBA").split()[-1])
            im = bg
        im.convert("RGB").save(dst, "JPEG", quality=80, optimize=True, progressive=True)
    else:
        im.save(dst, "PNG", optimize=True)
    print(f"{dst.stat().st_size / 1024:7.0f} KB  {name}")


if __name__ == "__main__":
    missing = [split(e)[0] for e in IMAGES.values() if not source_path(split(e)[0]).exists()]
    if missing:
        sys.exit("Missing source images:\n  " + "\n  ".join(missing))
    for name, rel in IMAGES.items():
        build(name, rel)
