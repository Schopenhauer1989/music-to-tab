# Music-to-Tab

This project turns recorded music into notation that a guitarist can use, while keeping transcription, arrangement, and instrument-specific fingering as distinct concerns.

## Language

**Full Mix**:
A complete song recording in which multiple instruments and voices may overlap.
_Avoid_: Song file, mixed song

**Stem**:
An audio track isolating one musical source or source family from a Full Mix.
_Avoid_: Track, channel

**Transcription**:
A symbolic representation of musical events inferred from audio, without implying that those events fit a particular instrument or player.
_Avoid_: Arrangement, tab generation

**Fingerstyle Arrangement**:
A reduction of the musically important parts of a Full Mix into a single-guitar performance that combines melody, bass, harmony, and rhythm selectively.
_Avoid_: Transcription, MIDI conversion

**Guitar Fingering**:
An assignment of symbolic notes to strings, frets, hand positions, and performance techniques on a guitar.
_Avoid_: Note detection

**Playable TAB**:
Guitar tablature whose notes, timing, and Guitar Fingering form a practically performable part, even when it simplifies the source music.
_Avoid_: Raw TAB, note dump

**Barely Playable TAB**:
A first-pass Playable TAB threshold: the main musical line is recognisable, timing is usable, and no obvious impossible string/fret or hand-span choices remain after bounded cleanup. It is an acceptance threshold for early pipeline output, not a claim of faithful or performance-ready arrangement.
_Avoid_: Finished TAB, faithful arrangement

**Symbolic Event Stream**:
Time-aligned musical events such as pitch, onset, offset, velocity, instrument label, or articulation inferred by Transcription. It does not imply Fingerstyle Arrangement, Guitar Fingering, or Playable TAB.
_Avoid_: TAB, arrangement

**Core Project**:
A deployable open-source project with usable inference code and obtainable pretrained weights that performs a material stage of the music-to-tab workflow.
_Avoid_: Paper repository, training-only code, academic demo
