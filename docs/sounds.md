# Where the sounds come from

Nearly everything you hear comes from the **Amiga version** of *Lure of the Temptress*. This page lists each sound, the recording it is made from, and how sure that choice is.

## Why the Amiga disks are needed

The two versions make sound in very different ways.

- **DOS, with an AdLib card:** the disks hold no recordings. Every sound is a list of notes, which a synthesiser chip plays. A door, a fire or a rat is an imitation made of tones.
- **Amiga:** the disks hold digital recordings (8-bit, about 7,500 to 22,700 samples per second): a door that creaks, water that drips, a fire that crackles, a woman's laugh. The music is played with recorded instruments too.

To my ears the Amiga version sounds far better, and good sound does as much for the mood of a dark dungeon as the pictures do. That is why this project asks for both versions: the DOS disks for the pictures, texts and story, the Amiga disks for the music and sound.

**No sound is in this repository.** The scripts read them from your own disks during the build.

## How sure is each choice?

- **Confirmed**: read from the Amiga program itself, or compared with a recording of the Amiga game.
- **By name**: the recordings carry names on the disks (`drip1`, `doropen1b`). The one whose name fits is used; its loudness follows the DOS version.
- **My choice**: I have not found out what the original plays here, so I picked a fitting recording from the Amiga disks.

## Music

The tunes are played from the Amiga's own notes and instruments (`INS1` to `ins24` on disk 1, and others) by `tools/amiga_music.py`.

| Where | Amiga tune | How sure |
|---|---|---|
| Introduction | 1, 2, 3 and 4, one after the other | Confirmed |
| The closing words of the ending | 5 | Confirmed |
| The barrel ride | 6 | Confirmed |

## Things that happen

| Sound | Recording | Disk | How sure |
|---|---|---|---|
| A door opens | `doropen1b` | 2 | By name |
| A door's hinges squeak | `dorsqweeclose1b` | 2 | By name; cut to the length the Amiga program loads |
| A door closes | `rolslam1b` | 2 | By name |
| The bolt of the cell door | `unlock` | 2 | By name |
| Dripping water in the cell | `drip1` | 2 | By name |
| The rat | `squeeek2` | 2 | By name |
| Fire, near and far | `flames1d` | 2 | By name |
| The rack in the torture room | `rak1` | 2 | By name |
| Thunder after the lightning at the cell window | `thunder3` | 2 | Confirmed that the Amiga plays it in this room; joining it to the lightning is my choice |
| Bricks move in the outer cell | `grating1` | 2 | Confirmed |
| The fall down the chute | `INS8`, as falling notes | 1, 2 and 4 | Confirmed |
| Landing at the sewer outlet | `landheavy2c` | 3 | Confirmed |
| Selena's laugh in the ending, and its echo | `femalaff`, `femeko10` | 4 | Confirmed; lowered as on the Amiga |
| Caught by the Skorl | `swish2b` and `landheavy2c` together | 3 | My choice |
| Liquid being poured | `pourliq1b` | 2 | My choice |
| Stone grinding in the caves | `grating1` | 2 | My choice |

## Background sounds of the places

**All of these are my choice.** I have not worked out which background sounds the original plays where. The quiet layers below are put together from the Amiga's recordings to suit each place. They are listed in `web/ambience.js`, where they are easy to change.

| Place | What you hear | Recordings |
|---|---|---|
| Streets and alleys | birds, now and then a dog | `finch1b`, `robin1b2`, `dog1`, `dog2` |
| The Castle Gate | also the clank of chains | `drawbridge1` |
| Magpie Courtyard | also laughter from the tavern | `laugh7.5`, `femalaff` |
| Smithy Street | also the smith at work | `rolanvil1b` |
| Blackfriars Row | also a bell | `rolbell1b` |
| The Forge | fire and anvil | `flames1d`, `rolanvil1b` |
| The Severed Arms | fire, drinks, laughter | `flames1d`, `pourliq1b`, `glassdown1b`, `laugh7.5` |
| The Magpie Tavern | fire, drinks, laughter | the same, with `femalaff` and `femeko10` |
| Taidgh's House | a drip | `drip1` |
| The Town Hall | a bird outside | `finch1b` |
| The Apothecary Shop | drips and pouring | `drip1`, `pourliq1b` |
| Monk's Lodge | a bell, birds outside | `rolbell1b`, `finch1b` |
| The Sewer Outlet | running water, drips | `water1b`, `drip1` |
| Red, Entrance, Green and Blue Cave, the cellar, the passage | drips | `drip1` |
| Dragon Cave | the dragon breathing, drips | `dragonbreath1b`, `drip1` |
| Kitchen | fire | `flames1d` |
| The dining rooms | sleeping Skorl | `snore1b`, `aarg7a`, `pigarg7.5` |
| Drawbridge and gateroom | chains and the winch | `drawbridge1`, `hoistankor1b` |

## The two sounds from the DOS version

The Amiga version does not play these, so they are made from the DOS disks. The notes are on `Disk1.vga`; `tools/adlib_sounds.py` plays them on an emulated AdLib card.

| Sound | DOS sound number |
|---|---|
| The keys jangling in the first room | 21 |
| A very short random noise in the first room | 66 |

They also let you hear the difference between the two versions for yourself.

## What is missing

The first room of the DOS version has a background sound and six more random noises that are not in this version. The Amiga plays thunder in place of the random noises; for the background sound I found nothing on its disks that clearly matches.

## Listening to them

After a build, the files are in `web/assets/amiga` (sounds), `web/assets/amiga/all` (every recording on the Amiga disks under its own name), `web/assets/amiga/music`, `web/assets/intro` and `web/assets/audio` (the two from DOS).
