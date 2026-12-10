"""cel: hand-inked cut-out animation, drawn entirely in code.

    from cel import *

pen (ink, fills, textures) -> features (faces, hands) -> rig (puppets) -> stage (sets, camera) -> film (shots, render).
"""
from .geom import Rand, bounds, clamp, ellipse, lerp, mirror, rect, rot, smooth
from .pen import FINE, INK, Pen, darker, lighter, mix
from .features import GOLD, LILAC, blush, brow, ear, eye, hand, jaw_warp, limb, mouth, nose_button, nose_hook, nose_wedge, stubble
from .motion import blink, breathe, ease, keys, mixd, pop, shake, snap, steps, twos, wiggle
from .rig import Puppet, grade, prop
from .stage import Frame, Set
from .finish import Caption, Finish, caption_typeface, chunk_words, plan_words
from .film import Film
