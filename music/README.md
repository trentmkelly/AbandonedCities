# Music

The discs found in cities. Each is one Python script that computes the whole track, note by note, and writes it into the mod:

```
python3 music/terminus.py                 # writes the OGG of the mod, and a WAV to listen to in maps/music
python3 music/studio.py terminus 40 55    # draws the spectrum from 40 to 55 s
```

They need numpy, scipy, matplotlib and ffmpeg. `studio.py` has what they share: filters, a room, the mastering and the drawing.

## What they should be like

- Light, mostly electronic, and a little lonely. Something a person made at home with a few old synthesizers, that leaves room for the
  sounds of the game. Few voices, each with a character of its own. A tune you could hum after the second time.
- A piece with a shape: it arrives, grows, turns somewhere unexpected, and leaves. Two to three and a half minutes. Nothing is looped
  for more than a few bars without something changing.
- Played by someone: notes are never all equally loud or exactly on time, instruments drift out of tune a little, chords are voiced so that each voice moves to a near note.
- Warm instead of sharp: little above 8 kHz, no harsh resonance, bass that small speakers can still hint at. Bright sounds are short and soft.
- Mono, because only mono sounds get quieter when you walk away from the jukebox. Depth comes from echo and filters.
- Ours from the first note to the last. Nothing may quote or closely resemble an existing tune, of this game or any other.
- Only sounds that were computed here, or from a source whose licence allows giving them away, named at the top of the script.

## How to check something you cannot hear

Look at it. `finish()` draws every track, and complains about clicks, holes and a limiter that works too hard. Beyond that, check the notes themselves
before they become sound: print each bar with its chord, look for clashes a semitone apart, for voices that leap without a reason, and for a bass in the way of the tune.
Then look at single voices on their own, closely.
