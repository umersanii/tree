# ASCII tree wallpaper

An animated golden tree made of text characters, for Hyprland with the
[illogical-impulse](https://github.com/end-4/dots-hyprland) Quickshell desktop.

![The tree through a day and the four seasons: blue hour, sunrise, birds shaped like music notes, a rain shower, sunset and a moonlit night](preview.gif)

| | |
|:-:|:-:|
| [![Blue hour, autumn](snapshots/blue-hour.jpg)](snapshots/blue-hour.jpg)<br>Blue hour, autumn | [![Sunrise, autumn](snapshots/sunrise.jpg)](snapshots/sunrise.jpg)<br>Sunrise, autumn |
| [![Music playing, spring](snapshots/music.jpg)](snapshots/music.jpg)<br>Music playing, spring | [![Rain, summer](snapshots/rain.jpg)](snapshots/rain.jpg)<br>Rain, summer |
| [![Thunderstorm, summer](snapshots/storm.jpg)](snapshots/storm.jpg)<br>Thunderstorm, summer | [![Snow, winter](snapshots/snow.jpg)](snapshots/snow.jpg)<br>Snow, winter |
| [![Sunset, summer](snapshots/sunset.jpg)](snapshots/sunset.jpg)<br>Sunset, summer | [![Moonlight, winter](snapshots/moonlight.jpg)](snapshots/moonlight.jpg)<br>Moonlight, winter |

- The sun and moon follow the local time, with the real moon phase
- Blue hour: about 25 minutes before sunrise and after sunset the sky turns deep blue, with a
  thin warm line on the horizon
- Volumetric light: rays pass through the crown and the branches cast shadows
- Bloom: sun, moon, bright stars, notes and the edge of the crown glow softly
- Clouds, rain, snow, fog, haze, hail and lightning follow the local weather: measured at the
  nearest airport within 50 km (reports from aviationweather.gov), and where there is no recent
  report, the [Open-Meteo](https://open-meteo.com) forecast. Neither needs a key
- Rain lands: drops burst on top of the crown and on the ground, it stays dry under the tree, and fewer leaves fly while it rains
- Leaves change colour a little every day: white in winter, pink blossom in spring, green in summer,
  gold in autumn
- Fallen leaves lie in a bell curve around the trunk, in the colour of the season on top,
  turning to soil further down
- The tree and ground shift slowly against the sky as the moon crosses it
- Wind follows the same reports, with random gusts. From about 16 km/h the hanging
  leaves blow sideways, the crown leans and loose leaves stream away (`meadow` only)
- While music plays, birds shaped like music notes fly by and flap to the beat, and
  rush off the screen when it stops; the leaves take on the colour of the album art
- Optional: bar, borders and keyboard follow the colour of the leaves or the album
- After the lid was closed or the screen locked, the sky moves on to the present instead
  of jumping there
- Four scenes: `meadow`, `lake`, `giant`, `island`
- Adapts to the graphics card: 20 fps on a separate card, 15 fps on one built into the
  processor, 10 fps when every visible workspace has a window open. On battery 10 and 5 fps

## Install

The patches were made against my own copy of illogical-impulse. On a stock copy
they need merging by hand. Back up `~/.config/quickshell/ii` first.

```fish
cp -r quickshell/* ~/.config/quickshell/ii/
for p in Background Config Weather
    patch -d ~/.config/quickshell/ii -p1 < patches/$p.patch
end
mkdir -p ~/.config/hypr/hyprland/scripts ~/Pictures/ascii-tree
cp hypr/hyprland/scripts/* ~/.config/hypr/hyprland/scripts/
cp -r wallpaper/. ~/Pictures/ascii-tree/
```

Then choose `~/Pictures/ascii-tree/ascii_golden_tree.png` as the wallpaper. The hidden
folder next to it holds the animation, so keep the two together.

The music part needs `python-numpy`, `playerctl`, `imagemagick` and `parec` (libpulse).
The beat is found in the sound your computer plays; the microphone is not used and
nothing is recorded. In browsers only music sites count.

### Colours of the desktop (optional)

This makes the bar black and white, with accents from the leaves or, while music
plays, from the album art. It replaces your matugen `colors.json` template, so back up
`~/.config/matugen` first.

```fish
cp -r matugen/* ~/.config/matugen/
patch -d ~/.config/quickshell/ii -p1 < patches/switchwall.patch
```

The keyboard scripts (`legion_rgb.sh`, `keyboard-music-sync.py`) are for a Lenovo
Legion with OpenRGB, and set the first OpenRGB device. Leave those two out on other
machines.

## Settings

In `~/.config/illogical-impulse/config.json`, under `background.animation`:

| Key | Values |
|---|---|
| `scene` | `meadow`, `lake`, `giant`, `island` |
| `tree` | `season`, `gold`, `amber`, `spring`, `summer`, `lateSummer`, `winter`, `thaw`, `pink`, `petals`, `red`, `silver` |
| `speed` | `1` is normal |
| `weather`, `dayNight` | `true` or `false` |

Try something for 30 seconds without changing the settings:

```fish
qs -c ii ipc call wallpaper previewScene island 30
qs -c ii ipc call wallpaper previewWeather storm 30
qs -c ii ipc call wallpaper previewTree red 30
qs -c ii ipc call wallpaper previewDay 30
qs -c ii ipc call wallpaper previewYear 40
qs -c ii ipc call wallpaper previewBirds 30
qs -c ii ipc call wallpaper previewReturn 8
```

## Editing the shader

```fish
cd quickshell/modules/ii/background/shaders
/usr/lib/qt6/bin/qsb --glsl "100 es,120,150" --hlsl 50 --msl 12 -o ascii-cloudbank.frag.qsb ascii-cloudbank.frag
```

`ascii-cloudbank-soft.frag` holds the light rays and the shade inside the crown, which
are drawn at a quarter of the resolution. Compile it the same way. The two files share
their uniforms and helper functions, so change those in both.

`ascii-bloom-bright.frag` picks what glows from a small copy of the picture, and
`ascii-bloom.frag` blurs it and adds it on top. Compile them the same way. For a stronger
or weaker glow change `property real bloom` in `AsciiAnimation.qml`; 0 turns it off.

Quickshell caches shaders by file name until it restarts, so rename the file (and
the reference in `AsciiAnimation.qml`) to see a change straight away.

## Benchmark

Share of the graphics card's time the wallpaper takes at 2560x1600, bloom included:

| Scene | Radeon 680M, 20 fps | 15 fps | 10 fps | RTX 3070 Ti Laptop, 20 fps | 10 fps |
|---|---|---|---|---|---|
| Dusk with music | 27.8% | 29.1% | 13.9% | 8.7% | 4.5% |
| Clear noon | 14.8% | 13.8% | 7.1% | 4.2% | 1.8% |
| Full moon | 20.2% | 15.9% | 9.6% | 5.9% | 2.3% |
| Night, no moon | 14.2% | 11.4% | 7.7% | 4.4% | 1.9% |
| Storm | 26.3% | 19.7% | 12.7% | 7.3% | 3.6% |
| Snow | 21.3% | 15.2% | 8.3% | 4.4% | 2.9% |
| Average | 20.8% | 17.5% | 9.9% | 5.8% | 2.8% |

One run each, both cards in the same laptop, through Vulkan. The Radeon is built into the
processor. Other programs were using the cards and clock speeds were not fixed, so read
these as a comparison and not as exact values. An earlier version of this table named the
wrong card: those numbers most likely came from the Radeon.

On a laptop with two cards the shell draws on the one the screen is connected to. To move
it to an NVIDIA card, add `//@ pragma Env __NV_PRIME_RENDER_OFFLOAD=1` at the top of
`shell.qml` and restart Quickshell. That frees the built-in card, but can keep the NVIDIA card
from switching itself off, which costs battery.

Measure your own (needs Quickshell, about 25 seconds). It draws the scenes underneath
your wallpaper, so nothing changes on screen:

```fish
python3 benchmark/benchmark.py
python3 benchmark/benchmark.py --screen HDMI-A-1 --step 50    # other monitor, 20 steps per second
python3 benchmark/benchmark.py --card 1                       # second graphics card
```

To compare with another version, scene by scene in one run:

```fish
git worktree add ../tree-before 83dfc1a
python3 benchmark/benchmark.py --compare ../tree-before/quickshell/modules/ii/background
```

## Growing another tree

The tree is not a drawing or a recording. `grow_tree.py` grows it from curves and
random numbers: trunk, limbs, roots, leaves, wind and falling leaves.

```fish
python3 grow_tree.py my_tree 23    # needs numpy, scipy and pillow; 23 is the seed
cp wallpaper/.ascii_golden_tree.anim/atlas.png my_tree/
```

Another seed gives another tree; this one is seed 7. `SIZE` near the top of the
script sets how much of the sky it fills. To use it, copy the contents of `my_tree`
over the files in `.ascii_golden_tree.anim`, then restart Quickshell.

## Credits

The letters in `atlas.png` are drawn with [IBM Plex Mono](https://github.com/IBM/plex)
(SIL Open Font License). The rest is GPL-3.0, like illogical-impulse.
