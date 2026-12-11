# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["skia-python", "numpy"]
# ///
"""Five-second reference study using the existing Eiffel cast and props."""
import os

import build as e

film = e.Film(out=os.path.join(e.HERE, "out", "reaction-test"), seed="eiffel-reaction", whoosh=False)


@film.shot("pitch", 0.9, into="cut", sfx=[(0.07, "whoosh")])
def pitch(fr):
    def cue(_line, word):
        return {0: 0.02, 1: 0.12, 4: 0.31, 6: 0.53}[word]
    e.gentlemen(fr, w=cue)


@film.shot("document", 0.87, into="cut", sfx=[(0.16, "heavy rubber stamp thumps down on paper")])
def document(fr):
    e.letter_(fr, ts=0.16)


@film.shot("buyer", 1.27, into="cut", sfx=[(0.27, "bright idea ding, small bell")])
def buyer(fr):
    t = fr.t2
    gaze = e.snap(t, 0.13, 0, 1, over=0.1, settle=0.13)
    surprise = e.snap(t, 0.27, 0, 1, over=0.11, settle=0.21)
    suspicion = e.snap(t, 0.72, 0, 1, over=0.10, settle=0.19)
    fr.camera3(540 - 30 * fr.u, 960, z=95 * surprise)
    e.salon_room(fr, dx=-270, dy=80, blur=4)
    e.rest(e.POISSON, t, 0.5, light=e.WIN)
    wary = e.ex(e.P0, gx=-0.9, bi=14, lid=0.36, turn=-0.32)
    open_face = e.ex(e.P0, gx=-0.85, bi=-21, bo=-12, lid=0.14, wide=0.8, jaw=72, turn=-0.19)
    expression = e.mixd(e.mixd(e.P0, wary, gaze), open_face, surprise)
    expression = e.mixd(expression, wary, suspicion)
    e.POISSON.set("head", rot=-7 * surprise + 4 * suspicion, dy=-23 * surprise,
                  st=expression)
    fr.puppet(e.POISSON, 505 + 20 * gaze, 2100, scale=1.46)


@film.shot("cash", 0.96, into="cut", cap_y=0.27, sfx=[(0.20, "thick wad of banknotes slapped into an open palm")])
def cash(fr):
    e.pays(fr, hits=(0.20, 0.41, 0.59, 0.75))


@film.shot("sold", 1.0, into="cut", sfx=[(0.19, "cash register cha-ching")])
def sold(fr):
    e.price_tag(fr, sold=fr.t >= 0.19)


film.captions([
    (0.9, 3.03, "The papers look real."),
    (3.03, 4.0, "The buyer pays."),
    (4.0, 5.0, "The tower isn't his."),
])

if __name__ == "__main__":
    film.run()
