#!/usr/bin/env python3
"""Times the wallpaper on the graphics card.

Draws it a second time, on the layer below your real wallpaper, so nothing changes on
screen. Each scene runs for a few seconds; the time per frame comes from Qt's own GPU
timers. Takes about 25 seconds, or 50 with --compare.

    python3 benchmark/benchmark.py                          this repository's version
    python3 benchmark/benchmark.py --compare DIR            against another folder with AsciiAnimation.qml
    python3 benchmark/benchmark.py --screen HDMI-A-1        another monitor
    python3 benchmark/benchmark.py --step 50                20 steps per second, as on an empty desktop
    python3 benchmark/benchmark.py --card 1                 the second graphics card, through Vulkan (0 is the first)

Other programs using the graphics card make the numbers higher and less steady, so
--compare shows the two versions in turn, scene by scene, within one run.
"""
import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCENES = {  # sa, sx: height and place of the sun; ma, mx: of the moon
    "warm-up": dict(sa=0.15, sx=0.9),
    "dusk with music": dict(sa=0.15, sx=0.9, cloud=0.18, birds=1),
    "clear noon": dict(sa=0.95, sx=0.5),
    "full moon": dict(sa=-0.7, ma=0.6, cloud=0.18),
    "night, no moon": dict(sa=-0.7),
    "storm": dict(sa=0.7, sx=0.7, rain=1, cloud=0.85, push=0.7, slant=0.7),
    "snow": dict(sa=0.7, sx=0.7, snow=0.6, snowCover=0.6, cloud=0.85),
}

SHELL = """
import Quickshell
import Quickshell.Wayland
import QtQuick
import "a" as A
import "b" as B
ShellRoot {
    id: r
    property var steps: %(steps)s
    property int i: 0
    property int n: 0
    readonly property real t: n * %(step)d / 1000
    function v(k, d) { return steps[i][2][k] ?? d }
    Component.onCompleted: console.log("STEP", steps[0][0], steps[0][1])
    Timer { interval: %(step)d; repeat: true; running: true; onTriggered: r.n++ }
    Timer {
        interval: %(hold)d; repeat: true; running: true
        onTriggered: if (r.i + 1 < r.steps.length) { r.i++; console.log("STEP", r.steps[r.i][0], r.steps[r.i][1]) } else Qt.quit()
    }
    Variants {
        model: Quickshell.screens.filter((s, k) => %(screen)s ? s.name === %(screen)s : k === 0)
        PanelWindow {
            id: panel
            required property var modelData
            screen: modelData
            WlrLayershell.layer: WlrLayer.Background
            WlrLayershell.namespace: "ascii-tree-benchmark"
            exclusionMode: ExclusionMode.Ignore
            anchors { top: true; bottom: true; left: true; right: true }
            color: "black"
            mask: Region {}
            Component.onCompleted: console.log("SCREEN", modelData.name, modelData.width, modelData.height)
            Loader { anchors.fill: parent; sourceComponent: r.steps[r.i][0] === "a" ? one : two }
            Component { id: one; A.AsciiAnimation { %(scene)s } }
            Component { id: two; B.AsciiAnimation { %(scene)s } }
        }
    }
}
"""


SCENE = """
                directory: %(anim)s
                meta: (%(meta)s)
                phase: 60.5 + r.t; fallTime: r.t; drift: 30 - r.t * 0.1; slant: r.v("slant", 0.14)
                leafAmount: 1; leafColor: "#f4f7fb"; leafShade: "#8d95a4"; moonPhase: 0.5
                sunAlt: r.v("sa", 0.15); sun: Qt.point(r.v("sx", 0.5), 0.865 - 0.735 * sunAlt)
                moonAlt: r.v("ma", -0.2); moon: Qt.point(r.v("mx", 0.3), 0.865 - 0.735 * moonAlt)
                cloud: r.v("cloud", 0); rain: r.v("rain", 0); snow: r.v("snow", 0)
                snowCover: r.v("snowCover", 0); push: r.v("push", 0)
                birds: r.v("birds", 0) ? 100 + r.t : 0; beat: 0.1
"""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--compare", type=Path, help="folder with another AsciiAnimation.qml and its shaders")
    p.add_argument("--anim", type=Path, default=REPO / "wallpaper/.ascii_golden_tree.anim")
    p.add_argument("--screen", default="", help="monitor name, by default the first one")
    p.add_argument("--step", type=int, default=100, help="milliseconds between steps")
    p.add_argument("--hold", type=int, default=3200, help="milliseconds per scene")
    p.add_argument("--card", type=int, help="number of the graphics card, by default the one Qt chooses")
    a = p.parse_args()

    with tempfile.TemporaryDirectory(prefix="ascii-tree-benchmark-") as tmp:
        tmp = Path(tmp)
        here = REPO / "quickshell/modules/ii/background"
        for name, folder in (("a", here), ("b", a.compare or here)):
            shutil.copytree(folder / "shaders", tmp / name / "shaders")
            for qml in folder.glob("Ascii*.qml"):
                # Weather normally fades in over seconds; here each scene starts at once
                (tmp / name / qml.name).write_text(re.sub(r"duration: \d+", "duration: 1", qml.read_text()))
        steps = [(v, name, props) for name, props in SCENES.items() for v in ("ab" if a.compare else "a")]
        scene = SCENE % dict(anim=json.dumps(str(a.anim.resolve())), meta=(a.anim / "meta.json").read_text())
        (tmp / "shell.qml").write_text(SHELL % dict(
            steps=json.dumps(steps), step=a.step, hold=a.hold, screen=json.dumps(a.screen), scene=scene))
        env = dict(os.environ, QSG_RHI_PROFILE="1", QSG_RENDER_TIMING="1",
                   QT_LOGGING_RULES="qt.scenegraph.time.renderloop=true;qt.rhi.general=true")
        if a.card is not None: # Qt times frames on every card with Vulkan, but not with OpenGL on NVIDIA
            env.update(QSG_RHI_BACKEND="vulkan", QT_VK_PHYSICAL_DEVICE_INDEX=str(a.card))
        run = subprocess.Popen(["qs", "-p", str(tmp / "shell.qml")], env=env, text=True,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        frames, scene, other = {}, None, []  # scene: version and name
        cards = {}
        for line in run.stdout:
            if m := re.search(r"STEP (\w) (.+)", line):
                scene = (m[1], m[2].strip())
                frames[scene] = []
            elif m := re.search(r"SCREEN (.+)", line):
                print(f"Screen {m[1].strip()}, {1000 / a.step:g} steps per second\n")
            elif m := re.search(r"GPU frame time was ([\d.]+)", line):
                if scene:
                    frames[scene].append((time.time(), float(m[1])))
            elif m := re.search(r"Physical device (\d+): '([^']+)'", line):
                cards[int(m[1])] = m[2]
            elif m := re.search(r"RENDERER: (.+?) VERSION", line):
                cards[None] = m[1]
            elif re.search("error|warn", line, re.I):
                other.append(line.strip())
        run.wait()

    frames = {k: v for k, v in frames.items() if k[1] != "warm-up"}
    if not any(frames.values()):
        raise SystemExit("No frames were timed.\n" + "\n".join(other[:10]))
    print(f"Card: {cards.get(a.card, 'unknown')}\n")
    print(f"{'scene':26}{'GPU busy':>10}{'per frame':>12}{'frames/s':>10}")
    for (version, name), seen in frames.items():
        if a.compare:
            name += " (here)" if version == "a" else " (other)"
        seen = seen[len(seen) // 2:]  # the first half may still be settling
        if len(seen) < 3:
            print(f"{name:26}  too few frames")
            continue
        span = seen[-1][0] - seen[0][0]
        busy = sum(ms for _, ms in seen[1:]) / span / 10
        print(f"{name:26}{busy:9.1f}%{statistics.median(ms for _, ms in seen):9.1f} ms{(len(seen) - 1) / span:10.1f}")


if __name__ == "__main__":
    main()
